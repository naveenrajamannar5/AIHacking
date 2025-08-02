"""Project management utilities for bug bounty automation."""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

class ProjectManager:
    """Manages bug bounty projects and their associated data."""
    
    def __init__(self, base_dir: str = "projects"):
        """Initialize project manager.
        
        Args:
            base_dir: Base directory for all projects
        """
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
    
    def create_project(
        self,
        name: str,
        platform: str = "hackerone",
        scope: Optional[List[str]] = None
    ) -> Path:
        """Create a new bug bounty project.
        
        Args:
            name: Name of the bug bounty program
            platform: Bug bounty platform (e.g., hackerone, bugcrowd)
            scope: List of in-scope targets
            
        Returns:
            Path to the created project directory
        """
        # Create timestamped directory
        timestamp = datetime.now().strftime("%Y%m%d")
        project_name = f"{name.lower().replace(' ', '_')}_{timestamp}"
        project_dir = self.base_dir / project_name
        
        # Create project structure
        dirs = [
            "recon",
            "scans/zap",
            "scans/burp",
            "scans/sqlmap",
            "exploits/xss",
            "exploits/sqli",
            "evidence/screenshots",
            "evidence/requests",
            "evidence/artifacts",
            "reports",
            "notes",
            "artifacts/scripts",
            "artifacts/tools"
        ]
        
        for d in dirs:
            (project_dir / d).mkdir(parents=True, exist_ok=True)
        
        # Create project metadata
        metadata = {
            "name": name,
            "platform": platform,
            "created_at": datetime.now().isoformat(),
            "scope": scope or [],
            "status": "active",
            "statistics": {
                "vulnerabilities_found": 0,
                "scans_completed": 0,
                "last_activity": datetime.now().isoformat()
            }
        }
        
        with open(project_dir / "project.json", "w") as f:
            json.dump(metadata, f, indent=4)
        
        # Create initial README
        readme_content = f"""# {name} Bug Bounty Notes

## Project Overview
- Program: {name}
- Platform: {platform}
- Created: {datetime.now().strftime('%Y-%m-%d')}

## Scope
{chr(10).join(f'- {target}' for target in (scope or []))}

## Timeline
- {datetime.now().strftime('%Y-%m-%d %H:%M')} - Project initialized

## Findings
<!-- Document vulnerabilities here -->

## Todo
- [ ] Initial reconnaissance
- [ ] Scope analysis
- [ ] Vulnerability scanning
- [ ] Manual testing
"""
        with open(project_dir / "notes" / "README.md", "w") as f:
            f.write(readme_content)
        
        return project_dir
    
    def get_project_path(self, name: str, timestamp: Optional[str] = None) -> Optional[Path]:
        """Get the path to a project directory.
        
        Args:
            name: Project name
            timestamp: Optional specific timestamp to match
            
        Returns:
            Path to the project directory if found, None otherwise
        """
        name_prefix = name.lower().replace(' ', '_')
        if timestamp:
            project_dir = self.base_dir / f"{name_prefix}_{timestamp}"
            return project_dir if project_dir.exists() else None
        
        # Find most recent matching project
        matching = sorted(
            [d for d in self.base_dir.iterdir() if d.name.startswith(name_prefix)],
            reverse=True
        )
        return matching[0] if matching else None
    
    def list_projects(self) -> List[Dict]:
        """List all projects and their metadata.
        
        Returns:
            List of project metadata dictionaries
        """
        projects = []
        for project_dir in self.base_dir.iterdir():
            if not project_dir.is_dir():
                continue
            
            metadata_file = project_dir / "project.json"
            if not metadata_file.exists():
                continue
            
            try:
                with open(metadata_file) as f:
                    metadata = json.load(f)
                metadata["directory"] = str(project_dir)
                projects.append(metadata)
            except json.JSONDecodeError:
                continue
        
        return sorted(projects, key=lambda p: p["created_at"], reverse=True)
    
    def archive_project(self, name: str, timestamp: Optional[str] = None):
        """Archive a project.
        
        Args:
            name: Project name
            timestamp: Optional specific timestamp to match
        """
        project_dir = self.get_project_path(name, timestamp)
        if not project_dir:
            raise ValueError(f"Project not found: {name}")
        
        metadata_file = project_dir / "project.json"
        if not metadata_file.exists():
            raise ValueError(f"Invalid project directory: {project_dir}")
        
        with open(metadata_file) as f:
            metadata = json.load(f)
        
        metadata["status"] = "archived"
        metadata["archived_at"] = datetime.now().isoformat()
        
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=4)
    
    def add_note(self, name: str, note: str, timestamp: Optional[str] = None):
        """Add a note to a project's README.
        
        Args:
            name: Project name
            note: Note content
            timestamp: Optional specific timestamp to match
        """
        project_dir = self.get_project_path(name, timestamp)
        if not project_dir:
            raise ValueError(f"Project not found: {name}")
        
        readme_file = project_dir / "notes" / "README.md"
        if not readme_file.exists():
            raise ValueError(f"README not found: {readme_file}")
        
        with open(readme_file) as f:
            content = f.read()
        
        # Add note to timeline section
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        timeline_entry = f"- {timestamp} - {note}"
        
        if "## Timeline" in content:
            content = content.replace(
                "## Timeline",
                f"## Timeline\n{timeline_entry}"
            )
        else:
            content += f"\n## Timeline\n{timeline_entry}\n"
        
        with open(readme_file, "w") as f:
            f.write(content) 