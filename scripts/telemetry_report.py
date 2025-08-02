#!/usr/bin/env python3
"""Generate telemetry reports for AIHacking."""
import json
from datetime import datetime
from pathlib import Path

from bountybot.telemetry import telemetry

def generate_markdown_report(data: dict) -> str:
    """Generate a markdown report from telemetry data.
    
    Args:
        data: Telemetry data dictionary
        
    Returns:
        Markdown formatted report
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = [
        f"# AIHacking Telemetry Report\n",
        f"Generated: {now}\n",
        
        "## Daily Summary\n",
        f"Date: {data['date']}\n",
        
        "### Activity\n",
        f"- Scans Completed: {data['scans_completed']}\n",
        f"- HTTP Requests: {data['performance']['http_requests']}\n",
        f"- Errors: {data['performance']['errors']}\n",
        f"- Error Rate: {data['performance']['error_rate']:.2%}\n",
        
        "### Vulnerabilities\n",
        f"- Total Found: {data['vulnerabilities']['total']}\n",
        "\nBy Type:\n",
    ]
    
    # Add vulnerability types
    for vuln_type, count in data['vulnerabilities']['by_type'].items():
        report.append(f"- {vuln_type}: {count}\n")
    
    report.extend([
        "\n### Costs\n",
        f"- OpenAI Tokens Used: {data['costs']['openai_tokens']:,}\n",
        f"- OpenAI Cost: {data['costs']['openai_cost']}\n",
        
        "\n### Hourly Activity\n",
        "```\n",
        "Hour  | Count\n",
        "------|-------\n"
    ])
    
    # Add hourly activity
    for hour, count in data['activity'].items():
        report.append(f"{hour:4}  | {count:5}\n")
    report.append("```\n")
    
    return "".join(report)

def main():
    """Generate and save telemetry reports."""
    # Get daily summary
    daily_data = telemetry.get_daily_summary()
    
    # Generate reports directory
    reports_dir = Path(__file__).resolve().parent.parent / "reports" / "telemetry"
    reports_dir.mkdir(parents=True, exist_ok=True)
    
    # Save JSON report
    json_file = reports_dir / f"telemetry_{daily_data['date']}.json"
    with open(json_file, "w") as f:
        json.dump(daily_data, f, indent=2)
    
    # Generate and save markdown report
    md_report = generate_markdown_report(daily_data)
    md_file = reports_dir / f"telemetry_{daily_data['date']}.md"
    with open(md_file, "w") as f:
        f.write(md_report)
    
    print(f"Reports generated:\n- {json_file}\n- {md_file}")

if __name__ == "__main__":
    main() 