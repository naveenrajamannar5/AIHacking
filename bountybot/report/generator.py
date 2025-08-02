"""Report generation for bug bounty findings."""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class ReportGenerator:
    """Generates comprehensive bug bounty reports."""
    
    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize report generator.
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = Path(output_dir or "data/reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_report(
        self,
        recon_dir: Optional[Path] = None,
        scan_dir: Optional[Path] = None,
        exploit_dir: Optional[Path] = None,
        evidence_dir: Optional[Path] = None
    ) -> Path:
        """Generate a comprehensive report.
        
        Args:
            recon_dir: Directory containing reconnaissance results
            scan_dir: Directory containing scan results
            exploit_dir: Directory containing exploit results
            evidence_dir: Directory containing evidence
            
        Returns:
            Path to generated report
        """
        # Use default paths if not provided
        recon_dir = recon_dir or Path("data/recon")
        scan_dir = scan_dir or Path("data/scans")
        exploit_dir = exploit_dir or Path("data/exploits")
        evidence_dir = evidence_dir or Path("data/evidence")
        
        # Collect data
        recon_data = self._load_recon_data(recon_dir)
        scan_data = self._load_scan_data(scan_dir)
        exploit_data = self._load_exploit_data(exploit_dir)
        evidence_data = self._load_evidence_data(evidence_dir)
        
        # Generate report content
        content = self._generate_content(
            recon_data,
            scan_data,
            exploit_data,
            evidence_data
        )
        
        # Save report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"report_{timestamp}.md"
        report_file.write_text(content)
        
        # Generate PDF version
        self._generate_pdf(report_file)
        
        return report_file
    
    def _load_recon_data(self, recon_dir: Path) -> Dict:
        """Load reconnaissance data.
        
        Args:
            recon_dir: Directory containing recon results
            
        Returns:
            Reconnaissance data
        """
        data = {}
        
        # Load domains
        domains_file = recon_dir / "domains.json"
        if domains_file.exists():
            with open(domains_file) as f:
                data["domains"] = json.load(f)
        
        # Load endpoints
        endpoints_file = recon_dir / "endpoints.json"
        if endpoints_file.exists():
            with open(endpoints_file) as f:
                data["endpoints"] = json.load(f)
        
        # Load assets
        assets_file = recon_dir / "assets.json"
        if assets_file.exists():
            with open(assets_file) as f:
                data["assets"] = json.load(f)
        
        return data
    
    def _load_scan_data(self, scan_dir: Path) -> Dict:
        """Load vulnerability scan data.
        
        Args:
            scan_dir: Directory containing scan results
            
        Returns:
            Scan data
        """
        data = {}
        
        # Load main results
        results_file = scan_dir / "scan_results.json"
        if results_file.exists():
            with open(results_file) as f:
                data["results"] = json.load(f)
        
        # Load tool-specific results
        for tool in ["zap", "burp", "sqlmap"]:
            tool_dir = scan_dir / tool
            if tool_dir.exists():
                data[tool] = {}
                # TODO: Load tool-specific results
        
        return data
    
    def _load_exploit_data(self, exploit_dir: Path) -> Dict:
        """Load exploitation data.
        
        Args:
            exploit_dir: Directory containing exploit results
            
        Returns:
            Exploit data
        """
        data = {}
        
        # Load main results
        results_file = exploit_dir / "exploit_results.json"
        if results_file.exists():
            with open(results_file) as f:
                data["results"] = json.load(f)
        
        # Load proof of concepts
        data["pocs"] = {}
        for vuln_type in ["xss", "sqli", "other"]:
            poc_dir = exploit_dir / vuln_type
            if poc_dir.exists():
                data["pocs"][vuln_type] = []
                for poc_file in poc_dir.glob("*.py"):
                    data["pocs"][vuln_type].append({
                        "id": poc_file.stem,
                        "code": poc_file.read_text()
                    })
                    
                    # Load documentation if exists
                    doc_file = poc_dir / f"{poc_file.stem}.md"
                    if doc_file.exists():
                        data["pocs"][vuln_type][-1]["documentation"] = doc_file.read_text()
        
        return data
    
    def _load_evidence_data(self, evidence_dir: Path) -> Dict:
        """Load evidence data.
        
        Args:
            evidence_dir: Directory containing evidence
            
        Returns:
            Evidence data
        """
        data = {}
        
        # Load main results
        results_file = evidence_dir / "post_exploit_results.json"
        if results_file.exists():
            with open(results_file) as f:
                data["results"] = json.load(f)
        
        # Load evidence files
        for subdir in ["screenshots", "requests", "artifacts"]:
            evidence_subdir = evidence_dir / subdir
            if evidence_subdir.exists():
                data[subdir] = []
                for evidence_file in evidence_subdir.iterdir():
                    if evidence_file.is_file():
                        data[subdir].append({
                            "name": evidence_file.name,
                            "path": str(evidence_file)
                        })
        
        return data
    
    def _generate_content(
        self,
        recon_data: Dict,
        scan_data: Dict,
        exploit_data: Dict,
        evidence_data: Dict
    ) -> str:
        """Generate report content.
        
        Args:
            recon_data: Reconnaissance data
            scan_data: Scan data
            exploit_data: Exploit data
            evidence_data: Evidence data
            
        Returns:
            Report content in markdown format
        """
        content = []
        
        # Add header
        content.append("# Bug Bounty Report")
        content.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Add executive summary
        content.append("## Executive Summary")
        content.append("\nTODO: Add executive summary\n")
        
        # Add scope
        content.append("## Scope")
        if "domains" in recon_data:
            content.append("\n### Domains")
            for domain in recon_data["domains"].get("domains", []):
                content.append(f"- {domain}")
        
        # Add findings
        content.append("\n## Findings")
        if "results" in scan_data:
            for vuln in scan_data["results"].get("vulnerabilities", []):
                content.append(f"\n### {vuln.get('title', 'Untitled Vulnerability')}")
                content.append(f"\n**Severity:** {vuln.get('severity', 'Unknown')}")
                content.append(f"\n**Description:** {vuln.get('description', 'No description')}")
                if "steps_to_reproduce" in vuln:
                    content.append("\n#### Steps to Reproduce")
                    content.append(vuln["steps_to_reproduce"])
        
        # Add proof of concepts
        if "pocs" in exploit_data:
            content.append("\n## Proof of Concepts")
            for vuln_type, pocs in exploit_data["pocs"].items():
                if pocs:
                    content.append(f"\n### {vuln_type.upper()} Exploits")
                    for poc in pocs:
                        content.append(f"\n#### {poc['id']}")
                        if "documentation" in poc:
                            content.append(poc["documentation"])
                        content.append("\n```python")
                        content.append(poc["code"])
                        content.append("```")
        
        # Add evidence
        content.append("\n## Evidence")
        for evidence_type in ["screenshots", "requests", "artifacts"]:
            if evidence_type in evidence_data and evidence_data[evidence_type]:
                content.append(f"\n### {evidence_type.title()}")
                for evidence in evidence_data[evidence_type]:
                    content.append(f"\n- [{evidence['name']}]({evidence['path']})")
        
        # Add recommendations
        content.append("\n## Recommendations")
        content.append("\nTODO: Add recommendations\n")
        
        return "\n".join(content)
    
    def _generate_pdf(self, markdown_file: Path):
        """Generate PDF version of the report.
        
        Args:
            markdown_file: Path to markdown report
        """
        # TODO: Implement PDF generation
        # - Use pandoc or similar tool
        # - Add styling and formatting
        # - Include images and diagrams
        pass 