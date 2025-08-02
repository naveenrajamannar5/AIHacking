"""
Report generation module for AIHacking bug bounty automation.
Generates comprehensive reports from recon, scan, and exploit data.
"""

import json
import logging
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

import markdown
from jinja2 import Environment, FileSystemLoader
from rich.progress import Progress

from .scanner import Vulnerability
from .exploits import ExploitResult
from .telemetry import telemetry
from .utils.notes import append_note
from .utils.secrets import get_openai_client

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ReportGenerator:
    """Main report generation class."""
    
    def __init__(
        self,
        data_dir: Optional[Path] = None,
        output_dir: Optional[Path] = None
    ):
        """Initialize the report generator with configuration."""
        self.data_dir = data_dir or Path(__file__).parent.parent / "data"
        self.output_dir = output_dir or Path(__file__).parent.parent / "reports"
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize telemetry
        telemetry.start_operation("report_generation")

    def generate_report(self) -> Dict[str, Path]:
        """Generate comprehensive bug bounty report.
        
        Returns:
            Dict containing paths to generated report files
        """
        try:
            # Load all input data
            data = self._load_data()
            
            # Generate report sections
            sections = []
            with Progress() as progress:
                task = progress.add_task(
                    "[cyan]Generating report sections...",
                    total=5
                )
                
                # Executive Summary
                sections.append(self._generate_executive_summary(data))
                progress.update(task, advance=1)
                
                # Recon Findings
                sections.append(self._generate_recon_section(data))
                progress.update(task, advance=1)
                
                # Vulnerabilities
                sections.append(self._generate_vulnerabilities_section(data))
                progress.update(task, advance=1)
                
                # Evidence & Cleanup
                sections.append(self._generate_evidence_section(data))
                progress.update(task, advance=1)
                
                # Recommendations
                sections.append(self._generate_recommendations_section(data))
                progress.update(task, advance=1)
            
            # Combine sections and save reports
            return self._save_reports(sections)
            
        except Exception as e:
            logger.error(f"Report generation failed: {str(e)}")
            append_note(f"Report generation failed: {str(e)}", "report")
            telemetry.increment("errors")
            raise

    def _load_data(self) -> Dict:
        """Load all input data files."""
        data = {}
        
        # Load recon data
        recon_file = self.data_dir / "recon.json"
        if recon_file.exists():
            with open(recon_file) as f:
                data["recon"] = json.load(f)
            with open(self.data_dir / "recon_summary.txt") as f:
                data["recon_summary"] = f.read()
        
        # Load scan results
        scan_file = self.data_dir / "scan_results.json"
        if scan_file.exists():
            with open(scan_file) as f:
                data["scan_results"] = json.load(f)
            with open(self.data_dir / "scan_report.md") as f:
                data["scan_report"] = f.read()
        
        # Load exploit results
        exploit_file = self.data_dir / "exploit_log.json"
        if exploit_file.exists():
            with open(exploit_file) as f:
                data["exploit_log"] = json.load(f)
        
        # Load cleanup data
        cleanup_file = self.data_dir / "cleanup.json"
        if cleanup_file.exists():
            with open(cleanup_file) as f:
                data["cleanup"] = json.load(f)
        
        return data

    def _generate_executive_summary(self, data: Dict) -> str:
        """Generate executive summary section."""
        client = get_openai_client()
        
        # Prepare summary data
        summary_data = {
            "recon_summary": data.get("recon_summary", "No recon data available"),
            "vulnerabilities": [
                {
                    "type": vuln["type"],
                    "severity": vuln["severity"],
                    "status": "Exploited" if vuln.get("exploited") else "Detected"
                }
                for vuln in data.get("scan_results", {}).get("vulnerabilities", [])
            ]
        }
        
        # Get AI-generated summary
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are a security expert. Generate an executive "
                              "summary for a bug bounty report. Focus on impact "
                              "and risk level. Be concise but comprehensive."
                },
                {
                    "role": "user",
                    "content": f"Generate executive summary for:\n{json.dumps(summary_data, indent=2)}"
                }
            ]
        )
        
        summary = response.choices[0].message.content
        
        # Record token usage
        telemetry.record_openai_usage(
            response.usage.total_tokens,
            response.usage.total_tokens * 0.002 / 1000
        )
        
        return "# Executive Summary\n\n" + summary

    def _generate_recon_section(self, data: Dict) -> str:
        """Generate reconnaissance findings section."""
        if "recon" not in data:
            return "# Reconnaissance\n\nNo reconnaissance data available."
        
        section = ["# Reconnaissance\n"]
        
        # Add scope summary
        if "scope" in data["recon"]:
            section.append("## Scope\n")
            section.append("| Type | Count |\n|------|-------|\n")
            for scope_type, items in data["recon"]["scope"].items():
                section.append(f"| {scope_type} | {len(items)} |\n")
        
        # Add findings
        if "findings" in data["recon"]:
            section.append("\n## Findings\n")
            for finding in data["recon"]["findings"]:
                section.append(f"\n### {finding['type']}\n")
                section.append(f"- **Source**: {finding['source']}\n")
                section.append(f"- **Details**: {finding['details']}\n")
        
        return "\n".join(section)

    def _generate_vulnerabilities_section(self, data: Dict) -> str:
        """Generate vulnerabilities section."""
        if "scan_results" not in data:
            return "# Vulnerabilities\n\nNo vulnerability data available."
        
        section = ["# Vulnerabilities\n"]
        
        # Group vulnerabilities by severity
        severity_order = ["Critical", "High", "Medium", "Low", "Info"]
        vulns_by_severity = {sev: [] for sev in severity_order}
        
        for vuln in data["scan_results"]["vulnerabilities"]:
            severity = vuln.get("severity", "Info")
            vulns_by_severity[severity].append(vuln)
        
        # Add vulnerability details
        for severity in severity_order:
            vulns = vulns_by_severity[severity]
            if not vulns:
                continue
            
            section.append(f"\n## {severity} Severity\n")
            for vuln in vulns:
                section.append(f"\n### {vuln['type']}\n")
                section.append(f"- **Location**: {vuln.get('location', 'N/A')}\n")
                section.append(f"- **Description**: {vuln.get('description', 'N/A')}\n")
                
                if "cvss" in vuln:
                    section.append(f"- **CVSS Score**: {vuln['cvss']}\n")
                
                if "remediation" in vuln:
                    section.append(f"\n**Remediation**:\n{vuln['remediation']}\n")
                
                # Add exploitation details if available
                exploit_details = next(
                    (exp for exp in data.get("exploit_log", {}).get("results", [])
                     if exp["vulnerability"]["type"] == vuln["type"]),
                    None
                )
                if exploit_details and exploit_details.get("success"):
                    section.append("\n**Exploitation Evidence**:\n")
                    section.append("```\n")
                    section.append(exploit_details.get("evidence", "No evidence recorded"))
                    section.append("\n```\n")
        
        return "\n".join(section)

    def _generate_evidence_section(self, data: Dict) -> str:
        """Generate evidence and cleanup section."""
        section = ["# Evidence & Cleanup\n"]
        
        # Add evidence summary
        if "cleanup" in data and "evidence_files" in data["cleanup"]:
            section.append("## Evidence Files\n")
            for file in data["cleanup"]["evidence_files"]:
                section.append(f"- {file}\n")
        
        # Add cleanup steps
        if "cleanup" in data and "steps" in data["cleanup"]:
            section.append("\n## Cleanup Actions\n")
            for i, step in enumerate(data["cleanup"]["steps"], 1):
                section.append(f"\n### Step {i}: {step['description']}\n")
                if step.get("commands"):
                    section.append("```bash\n")
                    for cmd in step["commands"]:
                        section.append(f"{cmd}\n")
                    section.append("```\n")
        
        return "\n".join(section)

    def _generate_recommendations_section(self, data: Dict) -> str:
        """Generate recommendations section using OpenAI."""
        client = get_openai_client()
        
        # Prepare vulnerability data
        vuln_data = {
            "vulnerabilities": data.get("scan_results", {}).get("vulnerabilities", []),
            "successful_exploits": [
                result["vulnerability"]
                for result in data.get("exploit_log", {}).get("results", [])
                if result["success"]
            ]
        }
        
        # Get AI-generated recommendations
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are a security expert. Generate prioritized "
                              "recommendations based on the vulnerabilities found. "
                              "Focus on actionable steps and best practices."
                },
                {
                    "role": "user",
                    "content": f"Generate recommendations for:\n{json.dumps(vuln_data, indent=2)}"
                }
            ]
        )
        
        recommendations = response.choices[0].message.content
        
        # Record token usage
        telemetry.record_openai_usage(
            response.usage.total_tokens,
            response.usage.total_tokens * 0.002 / 1000
        )
        
        return "# Recommendations\n\n" + recommendations

    def _save_reports(self, sections: List[str]) -> Dict[str, Path]:
        """Save reports in Markdown and PDF formats.
        
        Returns:
            Dict with paths to generated files
        """
        # Create timestamp for filenames
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        
        # Combine sections
        markdown_content = "\n\n".join(sections)
        
        # Save Markdown report
        md_path = self.output_dir / f"{timestamp}_report.md"
        with open(md_path, "w") as f:
            f.write(markdown_content)
        
        # Convert to PDF using pandoc
        pdf_path = self.output_dir / f"{timestamp}_report.pdf"
        try:
            subprocess.run(
                [
                    "pandoc",
                    str(md_path),
                    "-o", str(pdf_path),
                    "--from", "markdown",
                    "--pdf-engine", "xelatex",
                    "-V", "geometry:margin=1in"
                ],
                check=True,
                capture_output=True
            )
        except subprocess.CalledProcessError as e:
            logger.error(f"PDF conversion failed: {e.stderr.decode()}")
            append_note("PDF conversion failed - check pandoc installation", "report")
            telemetry.increment("errors")
            return {"markdown": md_path}
        except FileNotFoundError:
            logger.error("Pandoc not found - PDF conversion skipped")
            append_note("PDF conversion skipped - pandoc not installed", "report")
            return {"markdown": md_path}
        
        return {
            "markdown": md_path,
            "pdf": pdf_path
        }

    def __del__(self):
        """Cleanup and end telemetry."""
        try:
            telemetry.end_operation("report_generation")
        except Exception:
            pass

async def main():
    """Example usage of the ReportGenerator."""
    from .scanner import Vulnerability
    from .exploits import ExploitResult
    
    # Example data
    vuln = Vulnerability(
        type="SQL Injection",
        severity="Critical",
        confidence=0.9,
        description="SQL injection in login form",
        evidence={"payload": "' OR '1'='1"},
        affected_url="http://example.com/login",
        remediation="Use parameterized queries"
    )
    
    exploit_result = ExploitResult(
        vulnerability=vuln,
        success=True,
        proof={"response": "SQL error in response"},
        safe_to_report=True,
        steps_to_reproduce=[
            "1. Send malicious payload",
            "2. Observe SQL error"
        ]
    )
    
    generator = ReportGenerator('config.yaml')
    reports = generator.generate_report()
    
    print("Generated reports:", reports)

if __name__ == '__main__':
    import asyncio
    asyncio.run(main()) 