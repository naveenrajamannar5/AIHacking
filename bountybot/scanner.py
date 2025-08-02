"""
Scanner module for AIHacking bug bounty automation.
Handles vulnerability scanning and security testing.
"""

import asyncio
import logging
import json
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set, Union
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse, parse_qs

import aiohttp
import yaml
from bs4 import BeautifulSoup
import httpx
from rich.progress import Progress, TaskID
from zapv2 import ZAPv2

from .recon import ReconTarget
from .telemetry import telemetry
from .utils.notes import append_note
from .utils.secrets import get_openai_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Vulnerability:
    """Represents a discovered vulnerability."""
    type: str
    severity: str
    confidence: float
    description: str
    evidence: Dict[str, str]
    affected_url: str
    remediation: str

class VulnerabilityScanner:
    """Main vulnerability scanner class."""
    
    def __init__(self, config_path: str):
        """Initialize the vulnerability scanner with configuration."""
        self.config = self._load_config(config_path)
        self.session = None
        self.findings: Dict[str, List[Vulnerability]] = {}
        self._setup_plugins()

    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            return config
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            raise

    def _setup_plugins(self):
        """Initialize scanner plugins based on configuration."""
        self.active_plugins = []
        enabled_plugins = self.config['scanner']['plugins']['enabled']
        
        plugin_mapping = {
            'xss_scanner': self._scan_xss,
            'sqli_detector': self._scan_sqli,
            'ssrf_checker': self._scan_ssrf,
            'jwt_analyzer': self._scan_jwt
        }
        
        for plugin in enabled_plugins:
            if plugin in plugin_mapping:
                self.active_plugins.append(plugin_mapping[plugin])

    async def initialize(self):
        """Initialize async HTTP session with configured settings."""
        timeout = aiohttp.ClientTimeout(
            total=self.config['scanner']['timeout']['read'],
            connect=self.config['scanner']['timeout']['connect']
        )
        
        self.session = aiohttp.ClientSession(
            headers={
                'User-Agent': self.config['scanner']['user_agent'],
                'Accept': self.config['scanner']['headers']['Accept']
            },
            timeout=timeout
        )

    async def close(self):
        """Clean up resources."""
        if self.session:
            await self.session.close()

    async def scan_target(self, recon_data: ReconTarget) -> List[Vulnerability]:
        """Perform vulnerability scanning on a target."""
        logger.info(f"Starting vulnerability scan for {recon_data.domain}")
        
        self.findings[recon_data.domain] = []
        scan_tasks = []
        
        # Respect rate limits from config
        rate_limit = self.config['risk_budget']['max_requests_per_second']
        
        # Create a semaphore for rate limiting
        semaphore = asyncio.Semaphore(rate_limit)
        
        # Scan each endpoint with each active plugin
        for endpoint in recon_data.endpoints:
            url = f"https://{recon_data.domain}{endpoint}"
            for plugin in self.active_plugins:
                scan_tasks.append(
                    self._rate_limited_scan(semaphore, plugin, url)
                )
        
        # Run all scans concurrently with rate limiting
        await asyncio.gather(*scan_tasks)
        return self.findings[recon_data.domain]

    async def _rate_limited_scan(self, semaphore, scan_func, url: str):
        """Execute a scan with rate limiting."""
        async with semaphore:
            try:
                await scan_func(url)
                # Respect configured delay between requests
                await asyncio.sleep(1.0 / self.config['risk_budget']['max_requests_per_second'])
            except Exception as e:
                logger.error(f"Scan failed for {url}: {e}")

    async def _scan_xss(self, url: str):
        """Scan for XSS vulnerabilities."""
        payloads = [
            '<script>alert(1)</script>',
            '"><script>alert(1)</script>',
            '"><img src=x onerror=alert(1)>',
            "javascript:alert(1)"
        ]
        
        for payload in payloads:
            # Test URL parameters
            parsed = urlparse(url)
            if parsed.query:
                test_url = f"{url}&test={payload}"
            else:
                test_url = f"{url}?test={payload}"
                
            try:
                async with self.session.get(test_url) as resp:
                    if resp.status == 200:
                        content = await resp.text()
                        if payload in content:
                            self._add_finding(
                                url,
                                Vulnerability(
                                    type="XSS",
                                    severity="High",
                                    confidence=0.8,
                                    description="Reflected XSS vulnerability detected",
                                    evidence={
                                        "payload": payload,
                                        "url": test_url,
                                        "response": content[:200]
                                    },
                                    affected_url=url,
                                    remediation="Implement proper output encoding and CSP"
                                )
                            )
            except Exception as e:
                logger.error(f"XSS scan failed for {url}: {e}")

    async def _scan_sqli(self, url: str):
        """Scan for SQL injection vulnerabilities."""
        payloads = [
            "' OR '1'='1",
            "1' ORDER BY 1--",
            "1' UNION SELECT NULL--",
            "1' AND SLEEP(1)--"
        ]
        
        for payload in payloads:
            try:
                # Test URL parameters
                test_url = f"{url}?id={payload}"
                async with self.session.get(test_url) as resp:
                    if resp.status == 500:  # SQL error
                        self._add_finding(
                            url,
                            Vulnerability(
                                type="SQL Injection",
                                severity="Critical",
                                confidence=0.9,
                                description="Potential SQL injection vulnerability",
                                evidence={
                                    "payload": payload,
                                    "url": test_url,
                                    "response_code": resp.status
                                },
                                affected_url=url,
                                remediation="Use parameterized queries and input validation"
                            )
                        )
            except Exception as e:
                logger.error(f"SQLi scan failed for {url}: {e}")

    async def _scan_ssrf(self, url: str):
        """Scan for SSRF vulnerabilities."""
        test_endpoints = [
            "http://169.254.169.254/",  # AWS metadata
            "http://127.0.0.1/",        # localhost
            "http://0.0.0.0/"           # all interfaces
        ]
        
        for endpoint in test_endpoints:
            try:
                # Test URL parameters that might be used for SSRF
                test_url = f"{url}?url={endpoint}"
                async with self.session.get(test_url) as resp:
                    if resp.status == 200:
                        content = await resp.text()
                        if "metadata" in content.lower():
                            self._add_finding(
                                url,
                                Vulnerability(
                                    type="SSRF",
                                    severity="High",
                                    confidence=0.7,
                                    description="Potential SSRF vulnerability",
                                    evidence={
                                        "payload": endpoint,
                                        "url": test_url,
                                        "response": content[:200]
                                    },
                                    affected_url=url,
                                    remediation="Implement URL validation and whitelist"
                                )
                            )
            except Exception as e:
                logger.error(f"SSRF scan failed for {url}: {e}")

    async def _scan_jwt(self, url: str):
        """Analyze JWT tokens for vulnerabilities."""
        try:
            async with self.session.get(url) as resp:
                auth_header = resp.headers.get('Authorization')
                if auth_header and 'Bearer ' in auth_header:
                    token = auth_header.split('Bearer ')[1]
                    
                    # Check for common JWT vulnerabilities
                    if token.count('.') == 2:  # Valid JWT format
                        # Check for 'none' algorithm
                        header = token.split('.')[0]
                        if 'none' in header.lower():
                            self._add_finding(
                                url,
                                Vulnerability(
                                    type="JWT",
                                    severity="Critical",
                                    confidence=0.9,
                                    description="JWT uses 'none' algorithm",
                                    evidence={
                                        "token": token,
                                        "header": header
                                    },
                                    affected_url=url,
                                    remediation="Use strong JWT algorithms (RS256, ES256)"
                                )
                            )
        except Exception as e:
            logger.error(f"JWT scan failed for {url}: {e}")

    def _add_finding(self, domain: str, vulnerability: Vulnerability):
        """Add a vulnerability finding to the results."""
        if domain not in self.findings:
            self.findings[domain] = []
            
        # Check confidence threshold from config
        severity_threshold = self.config['risk_budget']['severity_thresholds'].get(
            vulnerability.severity.lower(), 0
        )
        
        if vulnerability.confidence * 100 >= severity_threshold:
            self.findings[domain].append(vulnerability)
            
            # Check auto-stop triggers
            self._check_auto_stop_triggers(domain)

    def _check_auto_stop_triggers(self, domain: str):
        """Check if scan should be stopped based on findings."""
        findings = self.findings[domain]
        triggers = self.config['risk_budget']['auto_stop_triggers']
        
        critical_count = sum(1 for v in findings if v.severity == "Critical")
        high_count = sum(1 for v in findings if v.severity == "High")
        
        if critical_count >= triggers['max_critical_findings']:
            logger.warning(f"Stopping scan: max critical findings ({critical_count}) reached")
            raise Exception("Max critical findings reached")
            
        if high_count >= triggers['max_high_findings']:
            logger.warning(f"Stopping scan: max high findings ({high_count}) reached")
            raise Exception("Max high findings reached")

    def generate_report(self, domain: str) -> dict:
        """Generate a report of scanning results."""
        if domain not in self.findings:
            raise ValueError(f"No scan results for {domain}")
            
        findings = self.findings[domain]
        return {
            'domain': domain,
            'total_vulnerabilities': len(findings),
            'severity_counts': {
                'Critical': sum(1 for v in findings if v.severity == "Critical"),
                'High': sum(1 for v in findings if v.severity == "High"),
                'Medium': sum(1 for v in findings if v.severity == "Medium"),
                'Low': sum(1 for v in findings if v.severity == "Low")
            },
            'findings': [
                {
                    'type': v.type,
                    'severity': v.severity,
                    'confidence': v.confidence,
                    'description': v.description,
                    'affected_url': v.affected_url,
                    'remediation': v.remediation,
                    'evidence': v.evidence
                }
                for v in findings
            ]
        }

class Scanner:
    """Handles vulnerability scanning operations."""
    
    def __init__(
        self,
        recon_results_path: Union[str, Path],
        output_dir: Optional[Path] = None,
        zap_api_key: Optional[str] = None,
        burp_api_key: Optional[str] = None,
        burp_port: int = 1337
    ):
        """Initialize scanner.
        
        Args:
            recon_results_path: Path to recon_results.json from recon phase
            output_dir: Directory to store results (default: bountybot/data)
            zap_api_key: OWASP ZAP API key
            burp_api_key: Burp Suite Enterprise/Pro API key
            burp_port: Burp Suite REST API port
        """
        self.output_dir = output_dir or Path(__file__).parent.parent / "data"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load recon results
        with open(recon_results_path) as f:
            self.recon_data = json.load(f)
        
        # Initialize scanners
        self.zap = ZAPv2(apikey=zap_api_key) if zap_api_key else None
        self.burp_api_key = burp_api_key
        self.burp_port = burp_port
        
        # Initialize result storage
        self.findings: List[Dict] = []
        
        # Initialize telemetry
        telemetry.start_operation("scan")
    
    def run_scans(self, use_sqlmap: bool = True):
        """Run all configured scans."""
        endpoints = self.recon_data["endpoints"]
        total_endpoints = len(endpoints)
        
        with Progress() as progress:
            task = progress.add_task(
                "[cyan]Scanning endpoints...",
                total=total_endpoints * (2 if self.burp_api_key else 1)
            )
            
            for endpoint in endpoints:
                # ZAP scan
                if self.zap:
                    self._run_zap_scan(endpoint, progress, task)
                
                # Burp scan
                if self.burp_api_key:
                    self._run_burp_scan(endpoint, progress, task)
                
                # SQLMap for endpoints with parameters
                if use_sqlmap and self._has_parameters(endpoint):
                    self._run_sqlmap_scan(endpoint)
        
        # Generate and save report
        self._save_results()
        self._generate_markdown_report()
    
    def _run_zap_scan(self, target: str, progress: Progress, task: TaskID):
        """Run OWASP ZAP scan."""
        try:
            # Spider the target
            logger.info(f"ZAP spidering {target}")
            self.zap.spider.scan(target)
            
            # Wait for spider to complete
            while int(self.zap.spider.status()) < 100:
                time.sleep(2)
            
            # Run active scan
            logger.info(f"ZAP active scanning {target}")
            self.zap.ascan.scan(target)
            
            # Wait for scan to complete
            while int(self.zap.ascan.status()) < 100:
                time.sleep(5)
            
            # Get results
            alerts = self.zap.core.alerts()
            for alert in alerts:
                finding = {
                    "source": "zap",
                    "type": alert["alert"],
                    "url": alert["url"],
                    "severity": alert["risk"],
                    "confidence": alert["confidence"],
                    "description": alert["description"],
                    "solution": alert["solution"]
                }
                self.findings.append(finding)
                
                append_note(
                    f"ZAP found {alert['risk']} risk issue: {alert['alert']} at {alert['url']}",
                    "scan"
                )
            
            progress.update(task, advance=1)
            telemetry.increment("zap_scans")
            
        except Exception as e:
            logger.error(f"ZAP scan failed for {target}: {str(e)}")
            append_note(f"ZAP scan failed for {target}: {str(e)}", "scan")
            telemetry.increment("errors")
    
    def _run_burp_scan(self, target: str, progress: Progress, task: TaskID):
        """Run Burp Suite scan."""
        try:
            # Start scan
            scan_id = self._burp_start_scan(target)
            if not scan_id:
                return
            
            # Poll scan status
            while not self._burp_is_scan_complete(scan_id):
                time.sleep(10)
            
            # Get results
            findings = self._burp_get_findings(scan_id)
            self.findings.extend(findings)
            
            progress.update(task, advance=1)
            telemetry.increment("burp_scans")
            
        except Exception as e:
            logger.error(f"Burp scan failed for {target}: {str(e)}")
            append_note(f"Burp scan failed for {target}: {str(e)}", "scan")
            telemetry.increment("errors")
    
    def _burp_start_scan(self, target: str) -> Optional[str]:
        """Start a Burp Suite scan."""
        url = f"http://localhost:{self.burp_port}/v0.1/scan"
        headers = {"Authorization": f"Bearer {self.burp_api_key}"}
        data = {"url": target}
        
        try:
            response = httpx.post(url, headers=headers, json=data)
            response.raise_for_status()
            return response.json()["scan_id"]
        except Exception as e:
            logger.error(f"Failed to start Burp scan: {str(e)}")
            return None
    
    def _burp_is_scan_complete(self, scan_id: str) -> bool:
        """Check if Burp Suite scan is complete."""
        url = f"http://localhost:{self.burp_port}/v0.1/scan/{scan_id}"
        headers = {"Authorization": f"Bearer {self.burp_api_key}"}
        
        try:
            response = httpx.get(url, headers=headers)
            response.raise_for_status()
            return response.json()["status"] == "completed"
        except Exception:
            return False
    
    def _burp_get_findings(self, scan_id: str) -> List[Dict]:
        """Get findings from Burp Suite scan."""
        url = f"http://localhost:{self.burp_port}/v0.1/scan/{scan_id}/findings"
        headers = {"Authorization": f"Bearer {self.burp_api_key}"}
        
        try:
            response = httpx.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            findings = []
            for issue in data["issues"]:
                finding = {
                    "source": "burp",
                    "type": issue["name"],
                    "url": issue["url"],
                    "severity": issue["severity"],
                    "confidence": issue.get("confidence", "certain"),
                    "description": issue["description"],
                    "solution": issue.get("remediation", "")
                }
                findings.append(finding)
                
                append_note(
                    f"Burp found {issue['severity']} severity issue: {issue['name']} at {issue['url']}",
                    "scan"
                )
            
            return findings
            
        except Exception as e:
            logger.error(f"Failed to get Burp findings: {str(e)}")
            return []
    
    def _run_sqlmap_scan(self, target: str):
        """Run SQLMap scan for parameter-based endpoints."""
        try:
            output_file = self.output_dir / f"sqlmap_{urlparse(target).netloc}.json"
            
            # Run SQLMap
            cmd = [
                "sqlmap",
                "-u", target,
                "--batch",  # Non-interactive mode
                "--random-agent",
                "--level", "2",
                "--risk", "2",
                "--output-dir", str(self.output_dir),
                "--threads", "4",
                "--json-output", str(output_file)
            ]
            
            subprocess.run(cmd, check=True)
            
            # Parse results
            if output_file.exists():
                with open(output_file) as f:
                    data = json.load(f)
                
                if data.get("vulnerabilities"):
                    for vuln in data["vulnerabilities"]:
                        finding = {
                            "source": "sqlmap",
                            "type": "SQL Injection",
                            "url": target,
                            "severity": "high",
                            "confidence": "certain",
                            "description": vuln["details"],
                            "solution": "Implement proper input validation and parameterized queries"
                        }
                        self.findings.append(finding)
                        
                        append_note(
                            f"SQLMap found SQL injection at {target}: {vuln['details']}",
                            "scan"
                        )
            
            telemetry.increment("sqlmap_scans")
            
        except Exception as e:
            logger.error(f"SQLMap scan failed for {target}: {str(e)}")
            append_note(f"SQLMap scan failed for {target}: {str(e)}", "scan")
            telemetry.increment("errors")
    
    def _has_parameters(self, url: str) -> bool:
        """Check if URL has parameters."""
        parsed = urlparse(url)
        return bool(parse_qs(parsed.query))
    
    def _save_results(self):
        """Save scan results to JSON."""
        results = {
            "timestamp": datetime.utcnow().isoformat(),
            "target": self.recon_data["target"],
            "findings": self.findings,
            "stats": {
                "total_findings": len(self.findings),
                "by_severity": self._count_by_severity(),
                "by_source": self._count_by_source()
            }
        }
        
        with open(self.output_dir / "scan_results.json", "w") as f:
            json.dump(results, f, indent=2)
    
    def _count_by_severity(self) -> Dict[str, int]:
        """Count findings by severity."""
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
        for finding in self.findings:
            severity = finding["severity"].lower()
            if severity in counts:
                counts[severity] += 1
        return counts
    
    def _count_by_source(self) -> Dict[str, int]:
        """Count findings by source."""
        counts = {"zap": 0, "burp": 0, "sqlmap": 0}
        for finding in self.findings:
            source = finding["source"].lower()
            if source in counts:
                counts[source] += 1
        return counts
    
    def _generate_markdown_report(self):
        """Generate human-readable Markdown report."""
        client = get_openai_client()
        
        # Get AI-generated severity assessment
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are a security expert. Review these scan findings and suggest severity levels and remediation priorities."
                },
                {
                    "role": "user",
                    "content": f"Analyze these scan findings:\n{json.dumps(self.findings, indent=2)}"
                }
            ]
        )
        
        ai_assessment = response.choices[0].message.content
        
        # Record token usage
        telemetry.record_openai_usage(
            response.usage.total_tokens,
            response.usage.total_tokens * 0.002 / 1000  # Approximate cost
        )
        
        # Generate report
        report = f"""# Scan Report

## Overview
- Target: {self.recon_data['target']}
- Scan Date: {datetime.utcnow().isoformat()}
- Total Findings: {len(self.findings)}

## Severity Distribution
{self._format_severity_counts()}

## Tool Distribution
{self._format_source_counts()}

## AI Assessment
{ai_assessment}

## Detailed Findings
{self._format_findings()}
"""
        
        with open(self.output_dir / "scan_report.md", "w") as f:
            f.write(report)
    
    def _format_severity_counts(self) -> str:
        """Format severity counts for Markdown."""
        counts = self._count_by_severity()
        return "\n".join([
            f"- {severity.title()}: {count}"
            for severity, count in counts.items()
        ])
    
    def _format_source_counts(self) -> str:
        """Format source counts for Markdown."""
        counts = self._count_by_source()
        return "\n".join([
            f"- {source.upper()}: {count}"
            for source, count in counts.items()
        ])
    
    def _format_findings(self) -> str:
        """Format findings for Markdown."""
        sections = []
        for finding in sorted(
            self.findings,
            key=lambda x: (
                ["critical", "high", "medium", "low", "info"].index(x["severity"].lower())
            )
        ):
            sections.append(f"""### {finding['type']}
- **Severity**: {finding['severity']}
- **Confidence**: {finding['confidence']}
- **URL**: {finding['url']}
- **Source**: {finding['source'].upper()}

**Description**:
{finding['description']}

**Solution**:
{finding['solution']}
""")
        
        return "\n\n".join(sections)
    
    def __del__(self):
        """Cleanup and end telemetry."""
        try:
            telemetry.end_operation("scan")
        except Exception:
            pass

async def main():
    """Example usage of the VulnerabilityScanner."""
    scanner = VulnerabilityScanner('config.yaml')
    await scanner.initialize()
    
    try:
        # Example ReconTarget
        target = ReconTarget(
            domain="example.com",
            ip_addresses=set(),
            subdomains=set(),
            open_ports={},
            technologies=set(),
            endpoints={"/api/users", "/login"}
        )
        
        findings = await scanner.scan_target(target)
        report = scanner.generate_report("example.com")
        print(yaml.dump(report, default_flow_style=False))
    finally:
        await scanner.close()

if __name__ == '__main__':
    asyncio.run(main()) 