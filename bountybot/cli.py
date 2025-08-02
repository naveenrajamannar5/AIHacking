"""Command-line interface for AIHacking bug bounty automation."""
import logging
import signal
import sys
from pathlib import Path
from typing import List, Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from bountybot.recon import ReconScanner
from bountybot.scanner import VulnerabilityScanner
from bountybot.exploits import ExploitManager
from bountybot.post_exploit import PostExploit
from bountybot.report import ReportGenerator
from bountybot.telemetry import telemetry
from bountybot.utils.notes import append_note
from bountybot.utils.secrets import budget_guard
from bountybot.utils.project import ProjectManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Typer app and console
app = typer.Typer(
    help="AI-powered bug bounty automation tool",
    no_args_is_help=True
)
console = Console()

# Global kill switch flag
kill_switch_activated = False

# Global project manager instance
project_manager = ProjectManager()

def handle_kill_switch(signum, frame):
    """Handle kill switch signal."""
    global kill_switch_activated
    kill_switch_activated = True
    console.print("\n[red]Kill switch activated! Stopping all operations...[/red]")
    sys.exit(1)

# Register signal handlers
signal.signal(signal.SIGINT, handle_kill_switch)
signal.signal(signal.SIGTERM, handle_kill_switch)

def check_kill_switch():
    """Check if kill switch is activated."""
    if kill_switch_activated:
        console.print("[red]Operation aborted by kill switch[/red]")
        sys.exit(1)

def validate_phases(skip: List[str], only: List[str]):
    """Validate phase selection."""
    valid_phases = {"recon", "scan", "exploit", "cleanup", "report"}
    
    if skip and only:
        raise typer.BadParameter("Cannot use both --skip and --only")
    
    if skip:
        invalid = set(skip) - valid_phases
        if invalid:
            raise typer.BadParameter(f"Invalid phases to skip: {', '.join(invalid)}")
    
    if only:
        invalid = set(only) - valid_phases
        if invalid:
            raise typer.BadParameter(f"Invalid phases to run: {', '.join(invalid)}")

def should_run_phase(phase: str, skip: List[str], only: List[str]) -> bool:
    """Check if a phase should be run."""
    if only:
        return phase in only
    return phase not in (skip or [])

@app.command()
def recon(
    target: str = typer.Argument(..., help="Target domain or URL"),
    project: Optional[str] = typer.Option(None, help="Project to associate with"),
    output: Optional[Path] = typer.Option(None, help="Output directory for results")
):
    """Run reconnaissance on a target."""
    if project:
        project_dir = project_manager.get_project_path(project)
        if not project_dir:
            typer.echo(f"Error: Project not found: {project}", err=True)
            raise typer.Exit(1)
        output = Path(project_dir) / "recon"
    
    scanner = ReconScanner()
    results = scanner.scan(target)
    # Save results to output directory

@app.command()
def scan(
    target_file: Path = typer.Option(..., help="JSON file with reconnaissance results"),
    project: Optional[str] = typer.Option(None, help="Project to associate with"),
    output: Optional[Path] = typer.Option(None, help="Output directory for results")
):
    """Run vulnerability scans on discovered targets."""
    if project:
        project_dir = project_manager.get_project_path(project)
        if not project_dir:
            typer.echo(f"Error: Project not found: {project}", err=True)
            raise typer.Exit(1)
        output = Path(project_dir) / "scans"
    
    scanner = VulnerabilityScanner()
    results = scanner.scan_targets(target_file)
    # Save results to output directory

@app.command()
def exploit(
    scan_file: Path = typer.Option(..., help="JSON file with scan results"),
    project: Optional[str] = typer.Option(None, help="Project to associate with"),
    output: Optional[Path] = typer.Option(None, help="Output directory for results")
):
    """Attempt to exploit discovered vulnerabilities."""
    if project:
        project_dir = project_manager.get_project_path(project)
        if not project_dir:
            typer.echo(f"Error: Project not found: {project}", err=True)
            raise typer.Exit(1)
        output = Path(project_dir) / "exploits"
    
    manager = ExploitManager()
    results = manager.run_exploits(scan_file)
    # Save results to output directory

@app.command()
def cleanup(
    exploit_file: Path = typer.Option(..., help="JSON file with exploitation results"),
    project: Optional[str] = typer.Option(None, help="Project to associate with"),
    output: Optional[Path] = typer.Option(None, help="Output directory for results")
):
    """Clean up after exploitation and collect evidence."""
    if project:
        project_dir = project_manager.get_project_path(project)
        if not project_dir:
            typer.echo(f"Error: Project not found: {project}", err=True)
            raise typer.Exit(1)
        output = Path(project_dir) / "evidence"
    
    manager = PostExploit()
    results = manager.cleanup(exploit_file)
    # Save results to output directory

@app.command()
def report(
    project: Optional[str] = typer.Option(None, help="Project to generate report for"),
    output: Optional[Path] = typer.Option(None, help="Output directory for report")
):
    """Generate a comprehensive report."""
    if project:
        project_dir = project_manager.get_project_path(project)
        if not project_dir:
            typer.echo(f"Error: Project not found: {project}", err=True)
            raise typer.Exit(1)
        output = Path(project_dir) / "reports"
    
    generator = ReportGenerator()
    report_path = generator.generate_report()
    typer.echo(f"Report generated: {report_path}")

@app.command()
def full(
    target: str = typer.Argument(..., help="Target domain or URL"),
    project: Optional[str] = typer.Option(None, help="Project to associate with"),
    skip: List[str] = typer.Option(None, help="Phases to skip"),
    only: List[str] = typer.Option(None, help="Only run specific phases"),
    no_kill_switch: bool = typer.Option(False, help="Disable the kill switch")
):
    """Run the full bug bounty automation pipeline."""
    if not no_kill_switch:
        import signal
        signal.signal(signal.SIGINT, lambda sig, frame: handle_kill_switch(sig, frame))
    
    if project:
        # Create new project if it doesn't exist
        if not project_manager.get_project_path(project):
            project_dir = project_manager.create_project(project, scope=[target])
            typer.echo(f"Created new project: {project_dir}")
    
    phases = {
        "recon": lambda: recon(target, project),
        "scan": lambda: scan(Path("data/recon.json"), project),
        "exploit": lambda: exploit(Path("data/scan_results.json"), project),
        "cleanup": lambda: cleanup(Path("data/exploit_log.json"), project),
        "report": lambda: report(project)
    }
    
    if only:
        phases = {k: v for k, v in phases.items() if k in only}
    elif skip:
        phases = {k: v for k, v in phases.items() if k not in skip}
    
    for phase_name, phase_func in phases.items():
        typer.echo(f"\nRunning phase: {phase_name}")
        try:
            phase_func()
        except Exception as e:
            typer.echo(f"Error in {phase_name} phase: {e}", err=True)
            if not no_kill_switch:
                handle_kill_switch(signal.SIGINT, None)

# Create project command group
project_app = typer.Typer(help="Manage bug bounty projects")
app.add_typer(project_app, name="project")

@project_app.command("new")
def project_new(
    name: str = typer.Argument(..., help="Name of the bug bounty program"),
    platform: str = typer.Option("hackerone", help="Bug bounty platform"),
    scope: List[str] = typer.Option(None, help="List of in-scope targets")
):
    """Create a new bug bounty project."""
    try:
        project_dir = project_manager.create_project(name, platform, scope)
        typer.echo(f"Created new project at: {project_dir}")
    except Exception as e:
        typer.echo(f"Error creating project: {e}", err=True)
        raise typer.Exit(1)

@project_app.command("list")
def project_list():
    """List all bug bounty projects."""
    projects = project_manager.list_projects()
    if not projects:
        typer.echo("No projects found.")
        return
    
    for project in projects:
        status = "🟢" if project["status"] == "active" else "⚫"
        typer.echo(f"{status} {project['name']} ({project['platform']})")
        typer.echo(f"   Directory: {project['directory']}")
        typer.echo(f"   Created: {project['created_at']}")
        if project["status"] == "archived":
            typer.echo(f"   Archived: {project.get('archived_at', 'Unknown')}")
        typer.echo("")

@project_app.command("archive")
def project_archive(
    name: str = typer.Argument(..., help="Name of the bug bounty program"),
    timestamp: Optional[str] = typer.Option(None, help="Specific project timestamp")
):
    """Archive a bug bounty project."""
    try:
        project_manager.archive_project(name, timestamp)
        typer.echo(f"Archived project: {name}")
    except Exception as e:
        typer.echo(f"Error archiving project: {e}", err=True)
        raise typer.Exit(1)

@project_app.command("note")
def project_note(
    name: str = typer.Argument(..., help="Name of the bug bounty program"),
    note: str = typer.Argument(..., help="Note content to add"),
    timestamp: Optional[str] = typer.Option(None, help="Specific project timestamp")
):
    """Add a note to a project."""
    try:
        project_manager.add_note(name, note, timestamp)
        typer.echo(f"Added note to project: {name}")
    except Exception as e:
        typer.echo(f"Error adding note: {e}", err=True)
        raise typer.Exit(1)

if __name__ == "__main__":
    app() 