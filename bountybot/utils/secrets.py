"""Utility functions for working with secrets and OpenAI budget control."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from dotenv import load_dotenv
import openai

# ---------------------------------------------------------------------------
# Environment loading
# ---------------------------------------------------------------------------

load_dotenv()  # Load variables from a local .env file if present

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY is None:
    raise EnvironmentError(
        "OPENAI_API_KEY not set. Provide it via environment variable or .env file."
    )

# Daily spend cap in USD (float). Defaults to 2 USD if not supplied.
DAILY_OPENAI_BUDGET_USD = float(os.getenv("DAILY_OPENAI_BUDGET_USD", "2"))

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
_USAGE_FILE = DATA_DIR / "openai_usage.json"

# Approximate cost per token in USD. Adjust to match the model actually used.
_TOKEN_RATE_USD = 0.00003  # 0.03 USD / 1 000 tokens


def _read_usage() -> dict[str, int]:
    """Return stored token usage keyed by date."""
    if _USAGE_FILE.exists():
        try:
            return json.loads(_USAGE_FILE.read_text())
        except json.JSONDecodeError:
            # Corrupted file → reset usage
            return {}
    return {}


def _write_usage(usage: dict[str, int]) -> None:
    """Persist usage dictionary as JSON."""
    _USAGE_FILE.write_text(json.dumps(usage, indent=2))


def budget_guard(num_tokens: int) -> None:
    """Raise *RuntimeError* if adding *num_tokens* would exceed daily budget.

    A very rough cost estimate is used. Tweak *_TOKEN_RATE_USD* if you need more
    accuracy. The function also records the token usage when the guard passes so
    that subsequent calls keep correct running totals.
    """
    today = datetime.utcnow().strftime("%Y-%m-%d")
    usage = _read_usage()

    today_tokens = usage.get(today, 0) + num_tokens
    today_cost = (today_tokens / 1000) * _TOKEN_RATE_USD

    if today_cost > DAILY_OPENAI_BUDGET_USD:
        raise RuntimeError(
            f"Daily OpenAI budget exceeded: ${today_cost:.4f} > ${DAILY_OPENAI_BUDGET_USD:.2f}"
        )

    usage[today] = today_tokens
    _write_usage(usage)


# ---------------------------------------------------------------------------
# OpenAI client helper
# ---------------------------------------------------------------------------


def get_openai_client():
    """Return an *openai* client configured with the secret API key."""

    # For *openai* ≥ 1.x the recommended usage is to create a Client instance.
    try:
        client = openai.OpenAI(api_key=OPENAI_API_KEY)  # type: ignore[attr-defined]
        return client
    except AttributeError:
        # Fallback for older SDK versions that rely on module-level state.
        openai.api_key = OPENAI_API_KEY
        return openai


class BudgetGuard:
    """Manages API usage budgets and costs."""
    
    def __init__(self, config_file: Optional[str] = None):
        """Initialize budget guard.
        
        Args:
            config_file: Path to budget configuration file
        """
        self.config_file = Path(config_file or "config/budget.json")
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
        if not self.config_file.exists():
            self._init_config()
        
        self.config = self._load_config()
    
    def _init_config(self):
        """Initialize default budget configuration."""
        default_config = {
            "monthly_budget": 100.0,  # Default $100/month
            "current_month": datetime.now().strftime("%Y-%m"),
            "current_spend": 0.0,
            "api_costs": {
                "openai": 0.002,  # Cost per 1K tokens
                "google_cloud": 0.001,  # Cost per API call
                "aws": 0.0001  # Cost per request
            }
        }
        
        with open(self.config_file, "w") as f:
            json.dump(default_config, f, indent=4)
    
    def _load_config(self) -> Dict:
        """Load budget configuration.
        
        Returns:
            Budget configuration dictionary
        """
        with open(self.config_file) as f:
            return json.load(f)
    
    def _save_config(self):
        """Save current budget configuration."""
        with open(self.config_file, "w") as f:
            json.dump(self.config, f, indent=4)
    
    def check_budget(self, service: str, units: float = 1.0) -> bool:
        """Check if operation is within budget.
        
        Args:
            service: Name of the API service
            units: Number of units (tokens, calls, etc.)
            
        Returns:
            True if operation is within budget, False otherwise
        """
        # Reset monthly budget if needed
        current_month = datetime.now().strftime("%Y-%m")
        if current_month != self.config["current_month"]:
            self.config["current_month"] = current_month
            self.config["current_spend"] = 0.0
            self._save_config()
        
        # Calculate cost
        unit_cost = self.config["api_costs"].get(service, 0.0)
        operation_cost = unit_cost * units
        
        # Check against budget
        projected_spend = self.config["current_spend"] + operation_cost
        return projected_spend <= self.config["monthly_budget"]
    
    def record_usage(self, service: str, units: float = 1.0):
        """Record API usage and update spend.
        
        Args:
            service: Name of the API service
            units: Number of units used
        """
        unit_cost = self.config["api_costs"].get(service, 0.0)
        operation_cost = unit_cost * units
        
        self.config["current_spend"] += operation_cost
        self._save_config()
    
    def get_remaining_budget(self) -> float:
        """Get remaining budget for current month.
        
        Returns:
            Remaining budget amount
        """
        return self.config["monthly_budget"] - self.config["current_spend"]
    
    def set_budget(self, amount: float):
        """Set monthly budget.
        
        Args:
            amount: Monthly budget amount
        """
        self.config["monthly_budget"] = amount
        self._save_config()
    
    def set_service_cost(self, service: str, cost: float):
        """Set cost per unit for a service.
        
        Args:
            service: Name of the API service
            cost: Cost per unit
        """
        self.config["api_costs"][service] = cost
        self._save_config()

# Global budget guard instance
budget_guard = BudgetGuard() 