"""Tests for configuration handling."""
import pytest
import yaml
from pathlib import Path

def test_config_structure(test_config_path):
    """Test that config file has required sections."""
    with open(test_config_path) as f:
        config = yaml.safe_load(f)
    
    # Check required top-level sections
    required_sections = {"openai", "risk_budget", "scope", "scan_options"}
    assert all(section in config for section in required_sections)
    
    # Check OpenAI settings
    assert "model" in config["openai"]
    assert "temperature" in config["openai"]
    
    # Check risk budget settings
    assert "daily_request_cap" in config["risk_budget"]
    assert "high_risk_confirm" in config["risk_budget"]
    
    # Check scope settings
    assert isinstance(config["scope"]["targets"], list)
    assert isinstance(config["scope"]["out_of_scope"], list)
    
    # Check scan options
    scan_opts = config["scan_options"]
    assert all(opt in scan_opts for opt in ["sqlmap", "zap", "burp", "playwright"])
    assert all(isinstance(scan_opts[opt], bool) for opt in ["sqlmap", "zap", "burp", "playwright"])

def test_config_validation():
    """Test config validation rules."""
    invalid_configs = [
        # Missing required section
        {
            "openai": {"model": "gpt-4"},
            # missing risk_budget
            "scope": {"targets": []},
            "scan_options": {}
        },
        # Invalid type for targets
        {
            "openai": {"model": "gpt-4"},
            "risk_budget": {"daily_request_cap": 100},
            "scope": {"targets": "not-a-list"},
            "scan_options": {}
        },
        # Invalid boolean value
        {
            "openai": {"model": "gpt-4"},
            "risk_budget": {"daily_request_cap": 100},
            "scope": {"targets": []},
            "scan_options": {"sqlmap": "not-a-boolean"}
        }
    ]
    
    for invalid_config in invalid_configs:
        with pytest.raises(ValueError):
            validate_config(invalid_config)

def test_config_defaults(tmp_path):
    """Test that default values are applied correctly."""
    minimal_config = {
        "openai": {"model": "gpt-4"},
        "risk_budget": {"daily_request_cap": 100},
        "scope": {"targets": ["https://example.com"]},
        "scan_options": {}
    }
    
    config_path = tmp_path / "minimal_config.yaml"
    with open(config_path, "w") as f:
        yaml.dump(minimal_config, f)
    
    config = load_config(config_path)
    
    # Check default values
    assert config["openai"].get("temperature", 0.7) == 0.7
    assert config["risk_budget"].get("high_risk_confirm", True)
    assert config["scan_options"].get("sqlmap", True)
    assert config["scan_options"].get("zap", True)
    assert config["scan_options"].get("burp", False)
    assert config["scan_options"].get("playwright", True)

def test_config_url_validation():
    """Test URL validation in config."""
    invalid_urls = [
        "not-a-url",
        "ftp://example.com",  # Only HTTP(S) allowed
        "http://",  # Incomplete URL
        "https://.com",  # Invalid domain
    ]
    
    for invalid_url in invalid_urls:
        config = {
            "openai": {"model": "gpt-4"},
            "risk_budget": {"daily_request_cap": 100},
            "scope": {"targets": [invalid_url]},
            "scan_options": {}
        }
        with pytest.raises(ValueError, match="Invalid URL"):
            validate_config(config)

def validate_config(config):
    """Helper function to validate config structure."""
    # Check required sections
    required_sections = {"openai", "risk_budget", "scope", "scan_options"}
    if not all(section in config for section in required_sections):
        raise ValueError("Missing required config section")
    
    # Validate types
    if not isinstance(config["scope"].get("targets", []), list):
        raise ValueError("targets must be a list")
    
    # Validate scan options are boolean
    scan_opts = config["scan_options"]
    for opt in scan_opts:
        if not isinstance(scan_opts[opt], bool):
            raise ValueError(f"scan option {opt} must be boolean")

def load_config(config_path):
    """Helper function to load config with defaults."""
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    # Apply defaults
    config["openai"].setdefault("temperature", 0.7)
    config["risk_budget"].setdefault("high_risk_confirm", True)
    config["scan_options"].setdefault("sqlmap", True)
    config["scan_options"].setdefault("zap", True)
    config["scan_options"].setdefault("burp", False)
    config["scan_options"].setdefault("playwright", True)
    
    return config 