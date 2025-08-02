"""Tests for the recon module."""
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest
import responses
from playwright.sync_api import Page, Browser

from bountybot.recon import Recon

@pytest.fixture
def recon(tmp_path):
    """Create a Recon instance with temporary storage."""
    return Recon("https://example.com", output_dir=tmp_path)

@pytest.fixture
def mock_page():
    """Create a mock Playwright page."""
    page = Mock(spec=Page)
    page.url = "https://example.com"
    page.content.return_value = """
        <html>
            <form>
                <input name="username" />
                <input name="password" />
            </form>
            <script>
                const config = {
                    apiKey: "test-key",
                    endpoint: "/api/v1"
                };
            </script>
        </html>
    """
    return page

@pytest.fixture
def mock_browser(mock_page):
    """Create a mock Playwright browser."""
    browser = Mock(spec=Browser)
    browser.new_page.return_value = mock_page
    return browser

@responses.activate
def test_whois_lookup(recon):
    """Test WHOIS lookup."""
    with patch("whois.whois") as mock_whois:
        mock_whois.return_value = {"domain_name": "example.com"}
        recon._whois_lookup()
        
        result_file = recon.output_dir / "whois.json"
        assert result_file.exists()
        with open(result_file) as f:
            data = json.load(f)
            assert data["domain_name"] == "example.com"

@responses.activate
def test_certificate_transparency(recon):
    """Test certificate transparency check."""
    responses.add(
        responses.GET,
        "https://crt.sh/?q=%.example.com&output=json",
        json=[{"name_value": "test.example.com"}],
        status=200
    )
    
    recon._check_crt_sh()
    assert "test.example.com" in recon.subdomains

@responses.activate
def test_github_dorks(recon):
    """Test GitHub dorking."""
    responses.add(
        responses.GET,
        "https://api.github.com/search/code",
        json={"total_count": 1, "items": [{"path": "config.json"}]},
        status=200
    )
    
    with patch.dict("os.environ", {"GITHUB_TOKEN": "test-token"}):
        recon._github_dorks()
    
    assert len(recon.github_findings) == 1
    assert recon.github_findings[0]["path"] == "config.json"

def test_amass_scan(recon):
    """Test Amass scanning."""
    mock_output = b"sub1.example.com\nsub2.example.com"
    
    with patch("subprocess.check_output") as mock_subprocess:
        mock_subprocess.return_value = mock_output
        recon._run_amass()
    
    assert "sub1.example.com" in recon.subdomains
    assert "sub2.example.com" in recon.subdomains

def test_nmap_scan(recon):
    """Test Nmap scanning."""
    recon.subdomains = {"test.example.com"}
    
    with patch("subprocess.check_output") as mock_subprocess:
        recon._run_nmap()
        mock_subprocess.assert_called_once()
        
        # Check if targets file was created
        targets_file = recon.output_dir / "nmap_targets.txt"
        assert targets_file.exists()
        assert "test.example.com" in targets_file.read_text()

def test_crawl_site(recon, mock_browser):
    """Test website crawling."""
    with patch("playwright.sync_api.sync_playwright") as mock_playwright:
        mock_playwright.return_value.__enter__.return_value.chromium.launch.return_value = mock_browser
        recon._crawl_site()
    
    assert "https://example.com" in recon.endpoints
    assert "username" in recon.parameters
    assert "password" in recon.parameters
    assert "apiKey" in recon.parameters
    assert "endpoint" in recon.parameters

def test_extract_info(recon, mock_page):
    """Test information extraction from page."""
    recon._extract_info(mock_page)
    
    # Check endpoints
    assert mock_page.url in recon.endpoints
    
    # Check parameters
    assert "username" in recon.parameters
    assert "password" in recon.parameters
    assert "apiKey" in recon.parameters
    
    # Check wordlist
    wordlist_file = recon.output_dir / "example.com-words.txt"
    assert wordlist_file.exists()
    content = wordlist_file.read_text()
    assert "apiKey" in content
    assert "endpoint" in content

def test_should_visit(recon):
    """Test URL filtering."""
    # Valid URLs
    assert recon._should_visit("https://example.com/api")
    assert recon._should_visit("https://example.com/docs")
    
    # Invalid URLs
    assert not recon._should_visit("https://other.com")
    assert not recon._should_visit("https://example.com/logout")
    assert not recon._should_visit("https://example.com/delete/123")

@patch("bountybot.recon.get_openai_client")
def test_generate_summary(mock_get_client, recon):
    """Test summary generation."""
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices[0].message.content = "Test summary"
    mock_client.chat.completions.create.return_value.usage.total_tokens = 100
    mock_get_client.return_value = mock_client
    
    summary = recon.generate_summary()
    assert summary == "Test summary"
    
    # Check if summary was saved
    summary_file = recon.output_dir / "recon_summary.txt"
    assert summary_file.exists()
    assert summary_file.read_text() == "Test summary"

def test_cleanup(recon):
    """Test cleanup and result saving."""
    recon.subdomains.add("test.example.com")
    recon.endpoints.add("https://example.com/api")
    recon.parameters.add("token")
    
    # Trigger cleanup
    recon.__del__()
    
    # Check if results were saved
    results_file = recon.output_dir / "recon_results.json"
    assert results_file.exists()
    
    with open(results_file) as f:
        data = json.load(f)
        assert "test.example.com" in data["subdomains"]
        assert "https://example.com/api" in data["endpoints"]
        assert "token" in data["parameters"] 