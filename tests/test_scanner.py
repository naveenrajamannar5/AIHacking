"""Tests for the scanner module."""
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest
import responses
from zapv2 import ZAPv2

from bountybot.scanner import Scanner

@pytest.fixture
def recon_data(tmp_path):
    """Create sample recon data."""
    data = {
        "target": "https://example.com",
        "endpoints": [
            "https://example.com/api/users",
            "https://example.com/login?user=test",
            "https://example.com/search"
        ],
        "parameters": ["user", "q", "token"]
    }
    
    recon_file = tmp_path / "recon_results.json"
    with open(recon_file, "w") as f:
        json.dump(data, f)
    
    return str(recon_file)

@pytest.fixture
def scanner(recon_data, tmp_path):
    """Create a Scanner instance."""
    return Scanner(
        recon_data,
        output_dir=tmp_path,
        zap_api_key="test-zap-key",
        burp_api_key="test-burp-key"
    )

def test_scanner_initialization(scanner, tmp_path):
    """Test scanner initialization."""
    assert scanner.zap is not None
    assert scanner.burp_api_key == "test-burp-key"
    assert scanner.burp_port == 1337
    assert scanner.output_dir == tmp_path
    assert len(scanner.findings) == 0

@patch("bountybot.scanner.ZAPv2")
def test_zap_scan(mock_zap, scanner):
    """Test ZAP scanning."""
    # Mock ZAP responses
    mock_instance = mock_zap.return_value
    mock_instance.spider.status.return_value = "100"
    mock_instance.ascan.status.return_value = "100"
    mock_instance.core.alerts.return_value = [{
        "alert": "XSS",
        "url": "https://example.com/api/users",
        "risk": "high",
        "confidence": "medium",
        "description": "XSS vulnerability found",
        "solution": "Escape user input"
    }]
    
    # Run scan
    scanner._run_zap_scan(
        "https://example.com/api/users",
        Mock(),
        Mock()
    )
    
    # Verify findings
    assert len(scanner.findings) == 1
    finding = scanner.findings[0]
    assert finding["source"] == "zap"
    assert finding["type"] == "XSS"
    assert finding["severity"] == "high"

@responses.activate
def test_burp_scan(scanner):
    """Test Burp Suite scanning."""
    # Mock Burp API responses
    responses.add(
        responses.POST,
        f"http://localhost:{scanner.burp_port}/v0.1/scan",
        json={"scan_id": "test-scan-1"},
        status=200
    )
    
    responses.add(
        responses.GET,
        f"http://localhost:{scanner.burp_port}/v0.1/scan/test-scan-1",
        json={"status": "completed"},
        status=200
    )
    
    responses.add(
        responses.GET,
        f"http://localhost:{scanner.burp_port}/v0.1/scan/test-scan-1/findings",
        json={
            "issues": [{
                "name": "SQL Injection",
                "url": "https://example.com/api/users",
                "severity": "high",
                "confidence": "certain",
                "description": "SQL injection vulnerability",
                "remediation": "Use parameterized queries"
            }]
        },
        status=200
    )
    
    # Run scan
    scanner._run_burp_scan(
        "https://example.com/api/users",
        Mock(),
        Mock()
    )
    
    # Verify findings
    assert len(scanner.findings) == 1
    finding = scanner.findings[0]
    assert finding["source"] == "burp"
    assert finding["type"] == "SQL Injection"
    assert finding["severity"] == "high"

def test_sqlmap_scan(scanner):
    """Test SQLMap scanning."""
    mock_output = {
        "vulnerabilities": [{
            "url": "https://example.com/api/users",
            "details": "SQL injection in 'id' parameter"
        }]
    }
    
    with patch("subprocess.run") as mock_run:
        # Create mock SQLMap output
        output_file = scanner.output_dir / "sqlmap_example.com.json"
        with open(output_file, "w") as f:
            json.dump(mock_output, f)
        
        # Run scan
        scanner._run_sqlmap_scan("https://example.com/api/users?id=1")
    
    # Verify findings
    assert len(scanner.findings) == 1
    finding = scanner.findings[0]
    assert finding["source"] == "sqlmap"
    assert finding["type"] == "SQL Injection"
    assert finding["severity"] == "high"

def test_has_parameters(scanner):
    """Test URL parameter detection."""
    assert scanner._has_parameters("https://example.com/api?q=test")
    assert scanner._has_parameters("https://example.com/search?q=test&page=1")
    assert not scanner._has_parameters("https://example.com/api")
    assert not scanner._has_parameters("https://example.com/")

def test_save_results(scanner, tmp_path):
    """Test results saving."""
    # Add some findings
    scanner.findings = [
        {
            "source": "zap",
            "type": "XSS",
            "url": "https://example.com/api",
            "severity": "high",
            "confidence": "medium",
            "description": "XSS found",
            "solution": "Escape input"
        },
        {
            "source": "burp",
            "type": "SQLi",
            "url": "https://example.com/users",
            "severity": "critical",
            "confidence": "certain",
            "description": "SQL injection",
            "solution": "Use prepared statements"
        }
    ]
    
    # Save results
    scanner._save_results()
    
    # Verify JSON output
    results_file = scanner.output_dir / "scan_results.json"
    assert results_file.exists()
    
    with open(results_file) as f:
        data = json.load(f)
        assert len(data["findings"]) == 2
        assert data["stats"]["total_findings"] == 2
        assert data["stats"]["by_severity"]["high"] == 1
        assert data["stats"]["by_severity"]["critical"] == 1
        assert data["stats"]["by_source"]["zap"] == 1
        assert data["stats"]["by_source"]["burp"] == 1

@patch("bountybot.scanner.get_openai_client")
def test_generate_markdown_report(mock_get_client, scanner, tmp_path):
    """Test Markdown report generation."""
    # Mock OpenAI response
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices[0].message.content = "Test assessment"
    mock_client.chat.completions.create.return_value.usage.total_tokens = 100
    mock_get_client.return_value = mock_client
    
    # Add a finding
    scanner.findings = [{
        "source": "zap",
        "type": "XSS",
        "url": "https://example.com/api",
        "severity": "high",
        "confidence": "medium",
        "description": "XSS vulnerability",
        "solution": "Escape user input"
    }]
    
    # Generate report
    scanner._generate_markdown_report()
    
    # Verify Markdown output
    report_file = scanner.output_dir / "scan_report.md"
    assert report_file.exists()
    
    content = report_file.read_text()
    assert "# Scan Report" in content
    assert "Test assessment" in content
    assert "XSS" in content
    assert "high" in content 