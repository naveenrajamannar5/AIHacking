# AIHacking Bug Bounty Automation

AI-powered bug bounty automation tool for efficient vulnerability discovery and reporting.

## Features

- Project-based bug bounty management
- Automated reconnaissance
- Vulnerability scanning
- Exploit generation and testing
- Evidence collection and cleanup
- Comprehensive reporting
- Budget management and telemetry

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/aihacking.git
cd aihacking
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

3. Install dependencies:
```bash
pip install -e ".[dev]"
```

4. Install additional tools:
```bash
# Linux/macOS
chmod +x scripts/install_tools.sh
./scripts/install_tools.sh

# Windows
scripts\install_tools.sh
```

## Usage

### Project Management

Create a new bug bounty project:
```bash
bountybot project new "Program Name" --platform hackerone --scope example.com,api.example.com
```

List existing projects:
```bash
bountybot project list
```

Add a note to a project:
```bash
bountybot project note "Program Name" "Found XSS in login form"
```

Archive a completed project:
```bash
bountybot project archive "Program Name"
```

### Running Tools

Run reconnaissance on a target:
```bash
bountybot recon example.com --project "Program Name"
```

Run vulnerability scans:
```bash
bountybot scan --project "Program Name"
```

Attempt exploits:
```bash
bountybot exploit --project "Program Name"
```

Clean up and collect evidence:
```bash
bountybot cleanup --project "Program Name"
```

Generate a report:
```bash
bountybot report --project "Program Name"
```

### Full Pipeline

Run the complete bug bounty pipeline:
```bash
bountybot full example.com --project "Program Name"
```

Skip specific phases:
```bash
bountybot full example.com --project "Program Name" --skip cleanup,report
```

Run only specific phases:
```bash
bountybot full example.com --project "Program Name" --only recon,scan
```

## Project Structure

```
projects/
└── program_name_YYYYMMDD/    # Unique directory with timestamp
    ├── recon/               # Reconnaissance data
    │   ├── domains.json     # Discovered domains
    │   ├── endpoints.json   # API endpoints
    │   └── assets.json      # Asset inventory
    │
    ├── scans/              # Vulnerability scan results
    │   ├── zap/            # ZAP scan results
    │   ├── burp/           # Burp scan results
    │   └── sqlmap/         # SQLMap outputs
    │
    ├── exploits/           # Proof of concepts
    │   ├── xss/            # XSS exploits
    │   ├── sqli/           # SQL injection exploits
    │   └── poc.json        # Exploit tracking
    │
    ├── evidence/           # Screenshots and logs
    │   ├── screenshots/     # Visual evidence
    │   ├── requests/       # HTTP logs
    │   └── artifacts/      # Other evidence
    │
    ├── reports/            # Generated reports
    │   ├── report.md       # Markdown report
    │   └── report.pdf      # PDF version
    │
    ├── notes/              # Manual notes
    │   └── README.md       # Auto-updated notes
    │
    ├── artifacts/          # Other project files
    │   ├── scripts/        # Custom scripts
    │   └── tools/          # Project-specific tools
    │
    └── project.json        # Project metadata
```

## Contributing

Please read [CONTRIBUTING.md](docs/CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

## Security

For security concerns, please read our [Security Policy](SECURITY.md).

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.