"""Tests for command-line interface."""
import json
import signal
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from scripts.bountybot import app, handle_kill_switch

# Initialize test runner
runner = CliRunner()

@pytest.fixture
def mock_budget_guard():
    """Mock budget guard context manager."""
    with patch("scripts.bountybot.budget_guard") as mock:
        mock.return_value.__enter__ = MagicMock()
        mock.return_value.__exit__ = MagicMock()
        yield mock

@pytest.fixture
def temp_workspace(tmp_path):
    """Create temporary workspace structure."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    reports_dir = tmp_path / "reports"
    reports_dir.mkdir()
    
    # Create mock data files
    recon_data = {
        "scope": {
            "domains": ["example.com"]
        }
    }
    with open(data_dir / "recon.json", "w") as f:
        json.dump(recon_data, f)
    
    scan_data = {
        "vulnerabilities": [
            {
                "type": "SQL Injection",
                "severity": "High"
            }
        ]
    }
    with open(data_dir / "scan_results.json", "w") as f:
        json.dump(scan_data, f)
    
    exploit_data = {
        "results": [
            {
                "success": True,
                "vulnerability": {
                    "type": "SQL Injection"
                }
            }
        ]
    }
    with open(data_dir / "exploit_log.json", "w") as f:
        json.dump(exploit_data, f)
    
    return tmp_path

def test_recon_command(mock_budget_guard, temp_workspace):
    """Test reconnaissance command."""
    with patch("scripts.bountybot.Recon") as mock_recon:
        mock_instance = MagicMock()
        mock_recon.return_value = mock_instance
        
        result = runner.invoke(
            app,
            ["recon", "example.com", "--output-dir", str(temp_workspace / "data")]
        )
        
        assert result.exit_code == 0
        mock_recon.assert_called_once()
        mock_instance.run.assert_called_once()

def test_scan_command(mock_budget_guard, temp_workspace):
    """Test scanning command."""
    with patch("scripts.bountybot.Scanner") as mock_scanner:
        mock_instance = MagicMock()
        mock_scanner.return_value = mock_instance
        
        result = runner.invoke(
            app,
            [
                "scan",
                "--target-file", str(temp_workspace / "data" / "recon.json"),
                "--output-dir", str(temp_workspace / "data")
            ]
        )
        
        assert result.exit_code == 0
        mock_scanner.assert_called_once()
        mock_instance.run.assert_called_once()

def test_exploit_command(mock_budget_guard, temp_workspace):
    """Test exploitation command."""
    with patch("scripts.bountybot.ExploitManager") as mock_exploit:
        mock_instance = MagicMock()
        mock_exploit.return_value = mock_instance
        
        result = runner.invoke(
            app,
            [
                "exploit",
                "--scan-file", str(temp_workspace / "data" / "scan_results.json"),
                "--output-dir", str(temp_workspace / "data"),
                "--max-retries", "3"
            ]
        )
        
        assert result.exit_code == 0
        mock_exploit.assert_called_once()
        mock_instance.run.assert_called_once()

def test_cleanup_command(mock_budget_guard, temp_workspace):
    """Test cleanup command."""
    with patch("scripts.bountybot.PostExploit") as mock_post_exploit:
        mock_instance = MagicMock()
        mock_instance.execute_cleanup.return_value = True
        mock_post_exploit.return_value = mock_instance
        
        result = runner.invoke(
            app,
            [
                "cleanup",
                "--exploit-file", str(temp_workspace / "data" / "exploit_log.json"),
                "--output-dir", str(temp_workspace / "data"),
                "--auto-confirm"
            ]
        )
        
        assert result.exit_code == 0
        mock_post_exploit.assert_called_once()
        mock_instance.process_results.assert_called_once()
        mock_instance.execute_cleanup.assert_called_once_with(confirm=False)

def test_report_command(mock_budget_guard, temp_workspace):
    """Test report generation command."""
    with patch("scripts.bountybot.ReportGenerator") as mock_report:
        mock_instance = MagicMock()
        mock_instance.generate_report.return_value = {
            "markdown": Path("report.md"),
            "pdf": Path("report.pdf")
        }
        mock_report.return_value = mock_instance
        
        result = runner.invoke(
            app,
            [
                "report",
                "--data-dir", str(temp_workspace / "data"),
                "--output-dir", str(temp_workspace / "reports")
            ]
        )
        
        assert result.exit_code == 0
        mock_report.assert_called_once()
        mock_instance.generate_report.assert_called_once()

def test_full_command(mock_budget_guard, temp_workspace):
    """Test full pipeline command."""
    with patch("scripts.bountybot.Recon") as mock_recon, \
         patch("scripts.bountybot.Scanner") as mock_scanner, \
         patch("scripts.bountybot.ExploitManager") as mock_exploit, \
         patch("scripts.bountybot.PostExploit") as mock_post_exploit, \
         patch("scripts.bountybot.ReportGenerator") as mock_report:
        
        # Configure mock instances
        mock_instances = {
            "recon": MagicMock(),
            "scanner": MagicMock(),
            "exploit": MagicMock(),
            "post_exploit": MagicMock(),
            "report": MagicMock()
        }
        mock_recon.return_value = mock_instances["recon"]
        mock_scanner.return_value = mock_instances["scanner"]
        mock_exploit.return_value = mock_instances["exploit"]
        mock_post_exploit.return_value = mock_instances["post_exploit"]
        mock_report.return_value = mock_instances["report"]
        
        # Run full pipeline
        result = runner.invoke(
            app,
            [
                "full",
                "example.com",
                "--output-dir", str(temp_workspace / "data")
            ]
        )
        
        assert result.exit_code == 0
        
        # Verify all phases were called
        mock_instances["recon"].run.assert_called_once()
        mock_instances["scanner"].run.assert_called_once()
        mock_instances["exploit"].run.assert_called_once()
        mock_instances["post_exploit"].process_results.assert_called_once()
        mock_instances["report"].generate_report.assert_called_once()

def test_full_command_with_skip(mock_budget_guard, temp_workspace):
    """Test full pipeline with skipped phases."""
    result = runner.invoke(
        app,
        [
            "full",
            "example.com",
            "--output-dir", str(temp_workspace / "data"),
            "--skip", "cleanup,report"
        ]
    )
    
    assert result.exit_code == 0

def test_full_command_with_only(mock_budget_guard, temp_workspace):
    """Test full pipeline with only specific phases."""
    result = runner.invoke(
        app,
        [
            "full",
            "example.com",
            "--output-dir", str(temp_workspace / "data"),
            "--only", "recon,scan"
        ]
    )
    
    assert result.exit_code == 0

def test_invalid_phase_selection():
    """Test invalid phase selection."""
    result = runner.invoke(
        app,
        [
            "full",
            "example.com",
            "--skip", "invalid_phase"
        ]
    )
    
    assert result.exit_code != 0
    assert "Invalid phases" in result.stdout

def test_kill_switch():
    """Test kill switch handler."""
    with pytest.raises(SystemExit):
        handle_kill_switch(signal.SIGINT, None)

def test_kill_switch_disabled(mock_budget_guard, temp_workspace):
    """Test pipeline with kill switch disabled."""
    result = runner.invoke(
        app,
        [
            "full",
            "example.com",
            "--output-dir", str(temp_workspace / "data"),
            "--no-kill-switch"
        ]
    )
    
    assert result.exit_code == 0

def test_skip_and_only_conflict():
    """Test using both skip and only flags."""
    result = runner.invoke(
        app,
        [
            "full",
            "example.com",
            "--skip", "cleanup",
            "--only", "recon"
        ]
    )
    
    assert result.exit_code != 0
    assert "Cannot use both" in result.stdout 