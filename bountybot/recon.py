"""
Reconnaissance module for AIHacking bug bounty automation.
Handles target discovery, enumeration, and initial information gathering.
"""

import asyncio
import logging
from typing import Dict, List, Optional, Set
import yaml
from dataclasses import dataclass
from urllib.parse import urlparse

import aiohttp
import dns.resolver
import whois
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
from pathlib import Path
import os

import httpx
from playwright.sync_api import sync_playwright
from rich.progress import Progress

from .telemetry import telemetry
from .utils.notes import append_note
from .utils.secrets import get_openai_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ReconTarget:
    """Target information for reconnaissance."""
    domain: str
    ip_addresses: Set[str]
    subdomains: Set[str]
    open_ports: Dict[str, List[int]]
    technologies: Set[str]
    endpoints: Set[str]

class ReconScanner:
    """Main reconnaissance scanner class."""
    
    def __init__(self, config_path: str):
        """Initialize the recon scanner with configuration."""
        self.config = self._load_config(config_path)
        self.session = None
        self.targets: Dict[str, ReconTarget] = {}

    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise

    async def initialize(self):
        """Initialize async HTTP session."""
        self.session = aiohttp.ClientSession(
            headers={'User-Agent': self.config['scanner']['user_agent']},
            timeout=aiohttp.ClientTimeout(
                total=self.config['scanner']['timeout']['read']
            )
        )

    async def close(self):
        """Clean up resources."""
        if self.session:
            await self.session.close()

    async def scan_target(self, domain: str) -> ReconTarget:
        """Perform full reconnaissance on a target domain."""
        logger.info(f"Starting reconnaissance for {domain}")
        
        target = ReconTarget(
            domain=domain,
            ip_addresses=set(),
            subdomains=set(),
            open_ports={},
            technologies=set(),
            endpoints=set()
        )

        try:
            # Run reconnaissance tasks concurrently
            tasks = [
                self._resolve_dns(target),
                self._enumerate_subdomains(target),
                self._detect_technologies(target),
                self._discover_endpoints(target)
            ]
            await asyncio.gather(*tasks)
            
            self.targets[domain] = target
            return target
            
        except Exception as e:
            logger.error(f"Reconnaissance failed for {domain}: {e}")
            raise

    async def _resolve_dns(self, target: ReconTarget):
        """Resolve DNS records for the target."""
        try:
            answers = dns.resolver.resolve(target.domain, 'A')
            target.ip_addresses.update(str(rdata) for rdata in answers)
            
            # Also try to get MX, NS, and TXT records
            for record_type in ['MX', 'NS', 'TXT']:
                try:
                    records = dns.resolver.resolve(target.domain, record_type)
                    logger.info(f"{record_type} records for {target.domain}: {records}")
                except dns.resolver.NoAnswer:
                    continue
                    
        except Exception as e:
            logger.error(f"DNS resolution failed for {target.domain}: {e}")

    async def _enumerate_subdomains(self, target: ReconTarget):
        """Enumerate subdomains using various techniques."""
        try:
            # Certificate transparency logs
            async with self.session.get(
                f"https://crt.sh/?q=%.{target.domain}&output=json"
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    for entry in data:
                        name = entry.get('name_value', '').lower()
                        if name and name.endswith(target.domain):
                            target.subdomains.add(name)

            # DNS brute force using common subdomain list
            common_subdomains = ['www', 'mail', 'remote', 'blog', 'dev', 
                               'staging', 'api', 'admin', 'test']
            for sub in common_subdomains:
                try:
                    hostname = f"{sub}.{target.domain}"
                    answers = dns.resolver.resolve(hostname, 'A')
                    target.subdomains.add(hostname)
                except dns.resolver.NXDOMAIN:
                    continue
                    
        except Exception as e:
            logger.error(f"Subdomain enumeration failed for {target.domain}: {e}")

    async def _detect_technologies(self, target: ReconTarget):
        """Detect technologies used by the target."""
        try:
            async with self.session.get(f"https://{target.domain}") as resp:
                if resp.status == 200:
                    html = await resp.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Check for common technology indicators
                    indicators = {
                        'WordPress': ['wp-content', 'wp-includes'],
                        'Django': ['csrfmiddlewaretoken', 'django'],
                        'React': ['react', 'react-root'],
                        'Angular': ['ng-', 'angular'],
                        'Vue.js': ['vue', 'v-'],
                        'jQuery': ['jquery'],
                        'Bootstrap': ['bootstrap'],
                    }
                    
                    for tech, patterns in indicators.items():
                        for pattern in patterns:
                            if pattern in html.lower():
                                target.technologies.add(tech)
                                break
                    
                    # Check response headers
                    for header, value in resp.headers.items():
                        if header.lower() in ['server', 'x-powered-by']:
                            target.technologies.add(value)
                            
        except Exception as e:
            logger.error(f"Technology detection failed for {target.domain}: {e}")

    async def _discover_endpoints(self, target: ReconTarget):
        """Discover endpoints and paths."""
        try:
            async with self.session.get(f"https://{target.domain}") as resp:
                if resp.status == 200:
                    html = await resp.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract links and paths
                    for link in soup.find_all(['a', 'link', 'script', 'img']):
                        href = link.get('href') or link.get('src')
                        if href:
                            parsed = urlparse(href)
                            if parsed.path:
                                target.endpoints.add(parsed.path)
                    
                    # Extract API endpoints from JavaScript
                    scripts = soup.find_all('script')
                    for script in scripts:
                        if script.string:
                            # Simple regex could be added here to find API endpoints
                            # For now, just look for common patterns
                            if '/api/' in script.string:
                                target.endpoints.add('/api/')
                                
        except Exception as e:
            logger.error(f"Endpoint discovery failed for {target.domain}: {e}")

    def generate_report(self, domain: str) -> dict:
        """Generate a report of reconnaissance findings."""
        target = self.targets.get(domain)
        if not target:
            raise ValueError(f"No reconnaissance data for {domain}")
            
        return {
            'domain': target.domain,
            'ip_addresses': list(target.ip_addresses),
            'subdomains': list(target.subdomains),
            'technologies': list(target.technologies),
            'endpoints': list(target.endpoints),
            'whois': self._get_whois_info(domain)
        }

    def _get_whois_info(self, domain: str) -> dict:
        """Get WHOIS information for the domain."""
        try:
            w = whois.whois(domain)
            return {
                'registrar': w.registrar,
                'creation_date': w.creation_date,
                'expiration_date': w.expiration_date,
                'updated_date': w.updated_date,
                'status': w.status
            }
        except Exception as e:
            logger.error(f"WHOIS lookup failed for {domain}: {e}")
            return {}

class Recon:
    """Handles reconnaissance operations."""
    
    def __init__(self, target_url: str, output_dir: Optional[Path] = None):
        """Initialize recon module.
        
        Args:
            target_url: Base URL to scan
            output_dir: Directory to store results (default: bountybot/data)
        """
        self.target_url = target_url
        self.base_domain = urlparse(target_url).netloc
        
        # Setup output directory
        self.output_dir = output_dir or Path(__file__).parent.parent / "data"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize result storage
        self.subdomains: Set[str] = set()
        self.endpoints: Set[str] = set()
        self.parameters: Set[str] = set()
        self.technologies: Dict[str, List[str]] = {}
        self.github_findings: List[Dict] = []
        
        # Initialize telemetry
        telemetry.start_operation("recon")
    
    def run_passive_recon(self):
        """Run passive reconnaissance."""
        with Progress() as progress:
            task1 = progress.add_task("[cyan]Running WHOIS lookup...", total=1)
            task2 = progress.add_task("[cyan]Checking certificate transparency...", total=1)
            task3 = progress.add_task("[cyan]Searching GitHub...", total=1)
            
            # WHOIS lookup
            self._whois_lookup()
            progress.update(task1, advance=1)
            
            # Certificate transparency
            self._check_crt_sh()
            progress.update(task2, advance=1)
            
            # GitHub dorks
            self._github_dorks()
            progress.update(task3, advance=1)
    
    def run_active_recon(self):
        """Run active reconnaissance."""
        with Progress() as progress:
            task1 = progress.add_task("[cyan]Running Amass...", total=1)
            task2 = progress.add_task("[cyan]Running Nmap...", total=1)
            task3 = progress.add_task("[cyan]Crawling website...", total=1)
            
            # Subdomain enumeration
            self._run_amass()
            progress.update(task1, advance=1)
            
            # Port scanning
            self._run_nmap()
            progress.update(task2, advance=1)
            
            # Web crawling
            self._crawl_site()
            progress.update(task3, advance=1)
    
    def _whois_lookup(self):
        """Perform WHOIS lookup."""
        try:
            import whois
            result = whois.whois(self.base_domain)
            self._save_result("whois.json", result)
            append_note(f"WHOIS lookup completed for {self.base_domain}", "recon")
        except Exception as e:
            append_note(f"WHOIS lookup failed: {str(e)}", "recon")
            telemetry.increment("errors")
    
    def _check_crt_sh(self):
        """Check certificate transparency logs."""
        url = f"https://crt.sh/?q=%.{self.base_domain}&output=json"
        try:
            response = httpx.get(url)
            response.raise_for_status()
            data = response.json()
            
            for cert in data:
                name_value = cert.get("name_value", "")
                domains = re.findall(r"[\w\-\.]+\." + re.escape(self.base_domain), name_value)
                self.subdomains.update(domains)
            
            self._save_result("crt_sh.json", list(self.subdomains))
            append_note(f"Found {len(self.subdomains)} subdomains in CT logs", "recon")
            
        except Exception as e:
            append_note(f"Certificate transparency check failed: {str(e)}", "recon")
            telemetry.increment("errors")
    
    def _github_dorks(self):
        """Search GitHub for exposed information."""
        dorks = [
            f"org:{self.base_domain}",
            f"filename:.env {self.base_domain}",
            f"filename:config {self.base_domain}",
            f"security {self.base_domain}",
            f"api_key {self.base_domain}"
        ]
        
        headers = {}
        if "GITHUB_TOKEN" in os.environ:
            headers["Authorization"] = f"token {os.environ['GITHUB_TOKEN']}"
        
        for dork in dorks:
            try:
                response = httpx.get(
                    "https://api.github.com/search/code",
                    params={"q": dork},
                    headers=headers
                )
                response.raise_for_status()
                data = response.json()
                
                if data["total_count"] > 0:
                    self.github_findings.extend(data["items"])
                    append_note(
                        f"Found {data['total_count']} results for GitHub dork: {dork}",
                        "recon"
                    )
                
            except Exception as e:
                append_note(f"GitHub search failed for {dork}: {str(e)}", "recon")
                telemetry.increment("errors")
        
        self._save_result("github_findings.json", self.github_findings)
    
    def _run_amass(self):
        """Run Amass for subdomain enumeration."""
        try:
            import subprocess
            output = subprocess.check_output([
                "amass", "enum",
                "-d", self.base_domain,
                "-o", str(self.output_dir / "amass_results.txt")
            ])
            
            with open(self.output_dir / "amass_results.txt") as f:
                new_subdomains = set(f.read().splitlines())
                self.subdomains.update(new_subdomains)
            
            append_note(
                f"Amass found {len(new_subdomains)} subdomains",
                "recon"
            )
            
        except Exception as e:
            append_note(f"Amass scan failed: {str(e)}", "recon")
            telemetry.increment("errors")
    
    def _run_nmap(self):
        """Run Nmap scan on discovered subdomains."""
        try:
            import subprocess
            targets = "\n".join(self.subdomains)
            
            with open(self.output_dir / "nmap_targets.txt", "w") as f:
                f.write(targets)
            
            output = subprocess.check_output([
                "nmap",
                "-iL", str(self.output_dir / "nmap_targets.txt"),
                "-oA", str(self.output_dir / "nmap_results"),
                "-sV", "--script=banner"
            ])
            
            append_note("Nmap scan completed", "recon")
            
        except Exception as e:
            append_note(f"Nmap scan failed: {str(e)}", "recon")
            telemetry.increment("errors")
    
    def _crawl_site(self):
        """Crawl website using Playwright."""
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            
            try:
                # Visit main page
                page.goto(self.target_url)
                self._extract_info(page)
                
                # Extract and visit links
                links = page.eval_on_selector_all("a[href]", "elements => elements.map(el => el.href)")
                for link in links:
                    if self._should_visit(link):
                        try:
                            page.goto(link)
                            self._extract_info(page)
                        except Exception as e:
                            append_note(f"Failed to visit {link}: {str(e)}", "recon")
                            telemetry.increment("errors")
                
                append_note(
                    f"Crawling completed: {len(self.endpoints)} endpoints, "
                    f"{len(self.parameters)} parameters",
                    "recon"
                )
                
            except Exception as e:
                append_note(f"Crawling failed: {str(e)}", "recon")
                telemetry.increment("errors")
            
            finally:
                browser.close()
    
    def _extract_info(self, page):
        """Extract information from a page."""
        # Extract endpoints
        self.endpoints.add(page.url)
        
        # Extract form parameters
        for form in page.query_selector_all("form"):
            for input_el in form.query_selector_all("input"):
                name = input_el.get_attribute("name")
                if name:
                    self.parameters.add(name)
        
        # Extract JavaScript variables and parameters
        js_content = page.content()
        param_matches = re.findall(r'["\'](\w+)[\'"]\s*:', js_content)
        self.parameters.update(param_matches)
        
        # Generate target-specific wordlist
        words = re.findall(r'\b\w+\b', js_content)
        wordlist_file = self.output_dir / f"{self.base_domain}-words.txt"
        with open(wordlist_file, "a") as f:
            f.write("\n".join(words))
    
    def _should_visit(self, url: str) -> bool:
        """Check if URL should be visited."""
        parsed = urlparse(url)
        return (
            parsed.netloc == self.base_domain and
            not any(pattern in url for pattern in [
                "logout", "signout", "delete", "remove"
            ])
        )
    
    def _save_result(self, filename: str, data: any):
        """Save result to JSON file."""
        with open(self.output_dir / filename, "w") as f:
            json.dump(data, f, indent=2, default=str)
    
    def generate_summary(self) -> str:
        """Generate summary of findings using OpenAI."""
        client = get_openai_client()
        
        # Prepare summary data
        summary_data = {
            "target": self.target_url,
            "subdomains": len(self.subdomains),
            "endpoints": len(self.endpoints),
            "parameters": len(self.parameters),
            "github_findings": len(self.github_findings),
            "technologies": self.technologies
        }
        
        # Get AI summary
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are a security reconnaissance expert. "
                              "Summarize the reconnaissance findings and suggest next steps."
                },
                {
                    "role": "user",
                    "content": f"Summarize these recon findings:\n{json.dumps(summary_data, indent=2)}"
                }
            ]
        )
        
        summary = response.choices[0].message.content
        
        # Save summary
        with open(self.output_dir / "recon_summary.txt", "w") as f:
            f.write(summary)
        
        # Record token usage
        telemetry.record_openai_usage(
            response.usage.total_tokens,
            response.usage.total_tokens * 0.002 / 1000  # Approximate cost
        )
        
        return summary
    
    def __del__(self):
        """Cleanup and save final results."""
        try:
            # Save all results
            self._save_result("recon_results.json", {
                "subdomains": list(self.subdomains),
                "endpoints": list(self.endpoints),
                "parameters": list(self.parameters),
                "technologies": self.technologies,
                "github_findings": self.github_findings,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # End telemetry
            telemetry.end_operation("recon")
            
        except Exception as e:
            append_note(f"Failed to save final results: {str(e)}", "recon")
            telemetry.increment("errors")

async def main():
    """Example usage of the ReconScanner."""
    scanner = ReconScanner('config.yaml')
    await scanner.initialize()
    
    try:
        target = await scanner.scan_target('example.com')
        report = scanner.generate_report('example.com')
        print(yaml.dump(report, default_flow_style=False))
    finally:
        await scanner.close()

if __name__ == '__main__':
    asyncio.run(main()) 