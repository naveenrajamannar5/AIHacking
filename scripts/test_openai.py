#!/usr/bin/env python
"""Quick smoke-test to verify OpenAI connectivity.

Usage (after setting OPENAI_API_KEY):

    poetry run python scripts/test_openai.py
"""
from __future__ import annotations

import json
from pathlib import Path

from bountybot.utils.secrets import budget_guard, get_openai_client


def main() -> None:
    client = get_openai_client()

    # Estimate ~10 tokens for the tiny request/response.
    budget_guard(10)

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # cheap model for connectivity check
        messages=[
            {"role": "system", "content": "ping bot"},
            {"role": "user", "content": "ping"},
        ],
    )

    out_path = (
        Path(__file__).resolve().parent.parent
        / "bountybot"
        / "data"
        / "openai_ping.json"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(response.model_dump(), indent=2))
    print(f"✅  Response saved to {out_path.relative_to(Path.cwd())}")


if __name__ == "__main__":
    main() 