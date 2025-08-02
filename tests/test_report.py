"""Tests for report generator module."""
import json
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from bountybot.report import ReportGenerator

# Test data
MOCK_RECON_DATA = {
    "scope": {
        "domains": ["example.com"],
        "subdomains": ["api.example.com", "admin.example.com"]
    },
    "findings": [
        {
            "type": "Subdomain",
            "source": "Amass",
            "details": "Found 2 subdomains"
        }
    ]
}

MOCK_SCAN_RESULTS = {
    "vulnerabilities": [
        {
            "type": "SQL Injection",
            "severity": "High",
            "location": "/api/users",
            "description": "Parameter 'id' is vulnerable",
            "cvss": 8.5,
            "remediation": "Use parameterized queries"
        }
    ]
}

MOCK_EXPLOIT_LOG = {
    "results": [
        {
            "success": True,
            "vulnerability": {
                "type": "SQL Injection",
                "severity": "High"
            },
            "evidence": "SELECT * FROM users;"
        }
    ]
}

MOCK_CLEANUP_DATA = {
    "evidence_files": ["/tmp/evidence1.txt"],
    "steps": [
        {
            "description": "Remove temporary files",
            "commands": ["rm /tmp/evidence1.txt"]
        }
    ]
}

@pytest.fixture
def temp_dir(tmp_path):
    """Create temporary directory structure."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    reports_dir = tmp_path / "reports"
    reports_dir.mkdir()
    
    # Create mock data files
    with open(data_dir / "recon.json", "w") as f:
        json.dump(MOCK_RECON_DATA, f)
    with open(data_dir / "recon_summary.txt", "w") as f:
        f.write("Found 2 subdomains")
    
    with open(data_dir / "scan_results.json", "w") as f:
        json.dump(MOCK_SCAN_RESULTS, f)
    with open(data_dir / "scan_report.md", "w") as f:
        f.write("# Scan Report\nFound SQL injection")
    
    with open(data_dir / "exploit_log.json", "w") as f:
        json.dump(MOCK_EXPLOIT_LOG, f)
    
    with open(data_dir / "cleanup.json", "w") as f:
        json.dump(MOCK_CLEANUP_DATA, f)
    
    return tmp_path

@pytest.fixture
def report_generator(temp_dir):
    """Create ReportGenerator instance with temp directories."""
    return ReportGenerator(
        data_dir=temp_dir / "data",
        output_dir=temp_dir / "reports"
    )

def test_init(report_generator):
    """Test initialization."""
    assert isinstance(report_generator.data_dir, Path)
    assert isinstance(report_generator.output_dir, Path)
    assert report_generator.output_dir.exists()

def test_load_data(report_generator):
    """Test data loading."""
    data = report_generator._load_data()
    
    assert "recon" in data
    assert data["recon"] == MOCK_RECON_DATA
    assert "recon_summary" in data
    assert "scan_results" in data
    assert data["scan_results"] == MOCK_SCAN_RESULTS
    assert "scan_report" in data
    assert "exploit_log" in data
    assert data["exploit_log"] == MOCK_EXPLOIT_LOG
    assert "cleanup" in data
    assert data["cleanup"] == MOCK_CLEANUP_DATA

@patch("bountybot.report.get_openai_client")
def test_generate_executive_summary(mock_get_client, report_generator):
    """Test executive summary generation."""
    # Mock OpenAI response
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(
            message=MagicMock(
                content="Executive summary content"
            )
        )
    ]
    mock_response.usage = MagicMock(total_tokens=100)
    mock_client.chat.completions.create.return_value = mock_response
    mock_get_client.return_value = mock_client
    
    data = report_generator._load_data()
    summary = report_generator._generate_executive_summary(data)
    
    assert summary.startswith("# Executive Summary\n")
    assert "Executive summary content" in summary

def test_generate_recon_section(report_generator):
    """Test reconnaissance section generation."""
    data = report_generator._load_data()
    section = report_generator._generate_recon_section(data)
    
    assert section.startswith("# Reconnaissance\n")
    assert "## Scope\n" in section
    assert "## Findings\n" in section
    assert "Found 2 subdomains" in section

def test_generate_vulnerabilities_section(report_generator):
    """Test vulnerabilities section generation."""
    data = report_generator._load_data()
    section = report_generator._generate_vulnerabilities_section(data)
    
    assert section.startswith("# Vulnerabilities\n")
    assert "## High Severity\n" in section
    assert "SQL Injection" in section
    assert "CVSS Score: 8.5" in section
    assert "Use parameterized queries" in section
    assert "SELECT * FROM users;" in section

def test_generate_evidence_section(report_generator):
    """Test evidence section generation."""
    data = report_generator._load_data()
    section = report_generator._generate_evidence_section(data)
    
    assert section.startswith("# Evidence & Cleanup\n")
    assert "## Evidence Files\n" in section
    assert "/tmp/evidence1.txt" in section
    assert "## Cleanup Actions\n" in section
    assert "Remove temporary files" in section

@patch("bountybot.report.get_openai_client")
def test_generate_recommendations_section(mock_get_client, report_generator):
    """Test recommendations section generation."""
    # Mock OpenAI response
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(
            message=MagicMock(
                content="Recommendations content"
            )
        )
    ]
    mock_response.usage = MagicMock(total_tokens=100)
    mock_client.chat.completions.create.return_value = mock_response
    mock_get_client.return_value = mock_client
    
    data = report_generator._load_data()
    section = report_generator._generate_recommendations_section(data)
    
    assert section.startswith("# Recommendations\n")
    assert "Recommendations content" in section

@patch("subprocess.run")
def test_save_reports_success(mock_run, report_generator):
    """Test successful report saving with PDF conversion."""
    sections = ["# Test Report", "## Section 1", "Content"]
    mock_run.return_value = MagicMock(returncode=0)
    
    result = report_generator._save_reports(sections)
    
    assert "markdown" in result
    assert "pdf" in result
    assert result["markdown"].exists()
    assert result["markdown"].suffix == ".md"
    assert result["pdf"].suffix == ".pdf"
    
    # Verify markdown content
    with open(result["markdown"]) as f:
        content = f.read()
        assert "# Test Report" in content
        assert "## Section 1" in content
        assert "Content" in content

@patch("subprocess.run", side_effect=FileNotFoundError)
def test_save_reports_no_pandoc(mock_run, report_generator):
    """Test report saving when pandoc is not available."""
    sections = ["# Test Report"]
    result = report_generator._save_reports(sections)
    
    assert "markdown" in result
    assert "pdf" not in result
    assert result["markdown"].exists()

@patch("bountybot.report.get_openai_client")
def test_generate_report(mock_get_client, report_generator):
    """Test full report generation."""
    # Mock OpenAI responses
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [
        MagicMock(
            message=MagicMock(
                content="Mock content"
            )
        )
    ]
    mock_response.usage = MagicMock(total_tokens=100)
    mock_client.chat.completions.create.return_value = mock_response
    mock_get_client.return_value = mock_client
    
    with patch("subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        result = report_generator.generate_report()
    
    assert "markdown" in result
    assert "pdf" in result
    assert result["markdown"].exists()
    assert result["pdf"].exists() 