"""Common test fixtures and configuration."""
import os
import pytest
from pathlib import Path
from unittest.mock import patch

@pytest.fixture
def temp_env():
    """Fixture to manage environment variables."""
    original_env = dict(os.environ)
    yield os.environ
    os.environ.clear()
    os.environ.update(original_env)

@pytest.fixture
def mock_openai_client():
    """Fixture to mock OpenAI client."""
    with patch("openai.OpenAI") as mock_client:
        yield mock_client

@pytest.fixture
def test_config_path(tmp_path):
    """Fixture to create a temporary config file."""
    config = tmp_path / "config.yaml"
    config.write_text("""
openai:
  model: gpt-4
  temperature: 0.7

risk_budget:
  daily_request_cap: 100
  high_risk_confirm: true

scope:
  targets: 
    - https://test.example.com
  out_of_scope:
    - https://admin.test.example.com

scan_options:
  sqlmap: true
  zap: true
  burp: false
  playwright: true
    """)
    return config

@pytest.fixture
def test_notes_dir(tmp_path):
    """Fixture to create a temporary notes directory."""
    notes_dir = tmp_path / "docs"
    notes_dir.mkdir()
    notes_file = notes_dir / "notes.md"
    notes_file.write_text("# Test Notes\n\n## Notes\n")
    return notes_dir 