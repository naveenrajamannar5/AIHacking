"""Tests for the secrets module."""
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from bountybot.utils.secrets import get_openai_client, budget_guard

def test_get_openai_client_missing_key(temp_env):
    """Test that get_openai_client raises error when API key is missing."""
    temp_env.pop("OPENAI_API_KEY", None)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        get_openai_client()

def test_get_openai_client_success(temp_env, mock_openai_client):
    """Test successful OpenAI client creation."""
    temp_env["OPENAI_API_KEY"] = "test-key"
    client = get_openai_client()
    assert client is not None
    mock_openai_client.assert_called_once_with(api_key="test-key")

def test_budget_guard_no_budget(temp_env):
    """Test budget_guard with no budget set."""
    temp_env.pop("DAILY_OPENAI_BUDGET_USD", None)
    # Should pass without budget
    budget_guard(1000)

def test_budget_guard_within_budget(temp_env):
    """Test budget_guard when within budget."""
    temp_env["DAILY_OPENAI_BUDGET_USD"] = "10"
    # Assuming $0.002 per 1K tokens for gpt-4
    budget_guard(4000)  # Should pass (4K tokens ≈ $0.008)

def test_budget_guard_exceeds_budget(temp_env):
    """Test budget_guard when exceeding budget."""
    temp_env["DAILY_OPENAI_BUDGET_USD"] = "0.001"
    with pytest.raises(ValueError, match="budget"):
        budget_guard(1000)  # Should fail (1K tokens ≈ $0.002)

@pytest.mark.parametrize("tokens,expected", [
    (0, True),
    (1000, True),
    (-1, False),
    (1000001, False),
])
def test_budget_guard_token_validation(temp_env, tokens, expected):
    """Test budget_guard token validation."""
    temp_env["DAILY_OPENAI_BUDGET_USD"] = "10"
    if expected:
        budget_guard(tokens)
    else:
        with pytest.raises(ValueError):
            budget_guard(tokens) 