#!/usr/bin/env python
"""Program evaluator for bug bounty programs.

Analyzes HackerOne/Bugcrowd program pages and provides an AI-powered
recommendation on whether to engage with the program.

Usage:
    poetry run python scripts/eval_program.py https://hackerone.com/program
    poetry run python scripts/eval_program.py https://bugcrowd.com/program
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import requests
from playwright.sync_api import sync_playwright

# Import secrets directly
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

from bountybot.utils.secrets import budget_guard, get_openai_client

# Estimated token usage for evaluation prompt + response
EVAL_TOKENS = 500


def extract_domain(url: str) -> str:
    """Get the domain from a URL, e.g. 'hackerone.com' from 'https://hackerone.com/foo'."""
    return urlparse(url).netloc.lower()


def get_program_details_h1(url: str) -> Dict[str, Any]:
    """Scrape program details from HackerOne."""
    with sync_playwright() as p:
        # Launch with more browser-like settings
        browser = p.chromium.launch(
            headless=True,  # True for production, False for debugging
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-features=IsolateOrigins,site-per-process",
            ],
        )
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        )
        page = context.new_page()

        # Navigate with timeout
        page.set_default_timeout(60000)
        page.goto(url, wait_until="networkidle")

        try:
            # Wait for any cookie banner/overlay and dismiss it
            cookie_button = page.get_by_role("button", name=re.compile("accept|agree|continue", re.I))
            if cookie_button:
                cookie_button.click()
        except:
            pass  # Ignore if no cookie banner

        # Extract program details
        try:
            # Program name is usually in h1
            name_elem = page.query_selector("h1")
            program_name = name_elem.text_content().strip() if name_elem else "Unknown Program"

            # Look for common date patterns
            date_pattern = r"\d{1,2}\s+[A-Za-z]+\s+\d{4}|\d{4}-\d{2}-\d{2}"
            page_text = page.content()
            dates = re.findall(date_pattern, page_text)
            last_updated = dates[0] if dates else None

            # Try multiple reward selectors
            reward_selectors = [
                ".spec-program-bounty-range",
                ".bounty-header",
                "text='Reward Range'",
                "text=/\\$[0-9,]+ - \\$[0-9,]+/",
            ]
            reward_range = "Not specified"
            for selector in reward_selectors:
                try:
                    elem = page.query_selector(selector)
                    if elem:
                        text = elem.text_content().strip()
                        if "$" in text:  # Likely found a reward
                            reward_range = text
                            break
                except:
                    continue

            # Count scope items - try multiple approaches
            in_scope_count = 0
            out_scope_count = 0
            
            scope_selectors = {
                "in": [
                    ".spec-asset-in-scope",
                    "[data-testid='scope-in-scope'] li",
                    ".scope-in",
                    "//h3[contains(text(), 'In scope')]/following-sibling::div//li",  # XPath
                    ".//div[contains(., 'In scope')]//li",  # XPath
                ],
                "out": [
                    ".spec-asset-out-of-scope",
                    "[data-testid='scope-out-of-scope'] li",
                    ".scope-out",
                    "//h3[contains(text(), 'Out of scope')]/following-sibling::div//li",  # XPath
                    ".//div[contains(., 'Out of scope')]//li",  # XPath
                ],
            }
            
            # Try each selector
            for selector in scope_selectors["in"]:
                try:
                    if selector.startswith("//") or selector.startswith(".//"):
                        # Use evaluate for XPath
                        items = page.evaluate("xpath=" + selector)
                    else:
                        items = page.query_selector_all(selector)
                    if items and len(items) > in_scope_count:
                        in_scope_count = len(items)
                except:
                    continue
                    
            for selector in scope_selectors["out"]:
                try:
                    if selector.startswith("//") or selector.startswith(".//"):
                        # Use evaluate for XPath
                        items = page.evaluate("xpath=" + selector)
                    else:
                        items = page.query_selector_all(selector)
                    if items and len(items) > out_scope_count:
                        out_scope_count = len(items)
                except:
                    continue

        finally:
            browser.close()

        return {
            "platform": "hackerone",
            "url": url,
            "program_name": program_name,
            "last_updated": last_updated,
            "reward_range": reward_range,
            "in_scope_count": in_scope_count,
            "out_scope_count": out_scope_count,
        }


def get_program_details_bugcrowd(url: str) -> Dict[str, Any]:
    """Scrape program details from Bugcrowd."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url)

        try:
            # Get program name
            name_elem = page.query_selector("h1")
            program_name = name_elem.text_content().strip() if name_elem else "Unknown Program"

            # Get last updated date
            updated_text = page.query_selector("text=Last Updated").text_content()
            last_updated = updated_text.split(":")[1].strip() if updated_text else None

            # Get reward range
            reward_text = page.query_selector("text=Responsible disclosure with rewards up to")
            reward_range = reward_text.text_content().strip() if reward_text else "Not specified"

            # Get scope info
            scope_rating = page.query_selector("text=out of 4")
            in_scope_count = int(scope_rating.text_content().split(" ")[0]) if scope_rating else 0
            
            # Get validation time and average payout
            validation_elem = page.query_selector("text=Validation within")
            validation_time = validation_elem.text_content().strip() if validation_elem else None
            
            payout_elem = page.query_selector("text=Average payout")
            avg_payout = payout_elem.text_content().strip() if payout_elem else None

        finally:
            browser.close()

        return {
            "platform": "bugcrowd",
            "url": url,
            "program_name": program_name,
            "last_updated": last_updated,
            "reward_range": reward_range,
            "in_scope_count": in_scope_count,
            "validation_time": validation_time,
            "average_payout": avg_payout
        }


def get_program_details(url: str) -> Dict[str, Any]:
    """Get program details from either platform."""
    domain = extract_domain(url)
    if "hackerone.com" in domain:
        return get_program_details_h1(url)
    elif "bugcrowd.com" in domain:
        return get_program_details_bugcrowd(url)
    else:
        raise ValueError(
            f"Unsupported platform: {domain}. Use HackerOne or Bugcrowd URLs only."
        )


def evaluate_program(details: Dict[str, Any]) -> Dict[str, Any]:
    """Use OpenAI to evaluate the program and provide a recommendation."""
    client = get_openai_client()

    # Guard against token usage
    budget_guard(EVAL_TOKENS)

    prompt = f"""Evaluate this bug bounty program and rate it 1-10:

Platform: {details['platform']}
Program URL: {details['url']}
Last Updated: {details['last_updated']}
Reward Range: {details['reward_range']}
In-Scope Targets: {details['in_scope_count']}
Out-of-Scope Targets: {details['out_scope_count']}

Consider:
1. Recency of updates (fresher = better)
2. Reward range (higher = better)
3. Scope breadth (more in-scope = better)
4. Ratio of in-scope to out-of-scope

Rate 1-10 and justify the score. Format as JSON:
{{
  "score": N,  # 1-10 integer
  "justification": "..."  # 2-3 sentences
}}"""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # Changed from gpt-3.5-turbo-json
        messages=[
            {"role": "system", "content": "You analyze bug bounty programs."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},  # This enables JSON mode
    )

    return json.loads(response.choices[0].message.content)


def main() -> None:
    """CLI entrypoint."""
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} PROGRAM_URL")
        sys.exit(1)

    url = sys.argv[1]
    print(f"\nAnalyzing {url}...")

    try:
        details = get_program_details(url)
        evaluation = evaluate_program(details)

        # Combine details and evaluation
        result = {
            "timestamp": datetime.utcnow().isoformat(),
            "program": details,
            "evaluation": evaluation,
        }

        # Save to data directory
        out_path = (
            Path(__file__).resolve().parent.parent
            / "bountybot"
            / "data"
            / "program_score.json"
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)

        with open(out_path, "w") as f:
            json.dump(result, f, indent=2)

        print("\nProgram Analysis:")
        print(f"• Last Updated: {details['last_updated']}")
        print(f"• Reward Range: {details['reward_range']}")
        print(f"• Scope: {details['in_scope_count']} in-scope, {details['out_scope_count']} out-of-scope")
        print(f"\nVerdict: {evaluation['score']}/10")
        print(f"Justification: {evaluation['justification']}")
        print(f"\nFull details saved to: {out_path}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main() 