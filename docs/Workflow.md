# AIHacking Workflow Documentation

## System Architecture

### Component Overview
```mermaid
graph TD
    subgraph Configuration
        A[config.yaml] --> B[Risk Budget]
        A --> C[Target Scope]
        A --> D[Scanner Settings]
        A --> E[OpenAI Config]
    end

    subgraph Core Workflow
        F[recon.py] --> G[ReconTarget]
        G --> H[scanner.py]
        H --> I[Vulnerability]
        I --> J[exploits.py]
        J --> K[ExploitResult]
        K --> L[post_exploit.py]
        L --> M[ImpactAnalysis]
        M --> N[report.py]
        N --> O[Reports]
    end

    subgraph Data Flow
        G -- "Domain Info" --> H
        I -- "Vuln Details" --> J
        K -- "Exploit Evidence" --> L
        M -- "Impact Data" --> N
    end

    subgraph Reports
        O --> P[HTML Report]
        O --> Q[Markdown Report]
        O --> R[JSON Report]
    end

    subgraph Reconnaissance
        F --> S[DNS Resolution]
        F --> T[Subdomain Enum]
        F --> U[Tech Detection]
        F --> V[Endpoint Discovery]
    end

    subgraph Scanner Plugins
        H --> W[XSS Scanner]
        H --> X[SQLi Detector]
        H --> Y[SSRF Checker]
        H --> Z[JWT Analyzer]
    end

    subgraph Exploit Verification
        J --> AA[Safe Payloads]
        J --> AB[PoC Generation]
        J --> AC[Safety Controls]
    end

    subgraph Impact Analysis
        L --> AD[Risk Scoring]
        L --> AE[Vuln Chaining]
        L --> AF[Asset Impact]
    end

    A --> F
    A --> H
    A --> J
    A --> L
    A --> N
```

### Operational Flow
```mermaid
sequenceDiagram
    participant User
    participant Config as config.yaml
    participant Recon as recon.py
    participant Scanner as scanner.py
    participant Exploits as exploits.py
    participant PostExploit as post_exploit.py
    participant Report as report.py

    User->>Config: Provide target and settings
    Config->>Recon: Load configuration
    
    Recon->>Recon: Initialize scanner
    Recon->>Recon: DNS resolution
    Recon->>Recon: Subdomain enumeration
    Recon->>Recon: Technology detection
    Recon->>Scanner: Pass ReconTarget

    Scanner->>Scanner: Initialize plugins
    Scanner->>Scanner: Run vulnerability scans
    Scanner->>Exploits: Pass Vulnerabilities

    Exploits->>Exploits: Safe verification
    Exploits->>Exploits: Generate PoC
    Exploits->>PostExploit: Pass ExploitResults

    PostExploit->>PostExploit: Impact analysis
    PostExploit->>PostExploit: Chain detection
    PostExploit->>Report: Pass ImpactAnalysis

    Report->>Report: Generate reports
    Report->>User: Return findings
```

### How to Use
```mermaid
sequenceDiagram
    participant User
    participant Setup
    participant Config
    participant Tool
    participant Reports

    User->>Setup: 1. Install dependencies
    Note over Setup: poetry install

    User->>Config: 2. Configure tool
    Note over Config: Edit config.yaml
    Note over Config: Set API keys
    Note over Config: Define scope

    User->>Tool: 3. Run scan
    Note over Tool: python -m bountybot scan
    Tool->>Tool: Reconnaissance
    Tool->>Tool: Vulnerability Scanning
    Tool->>Tool: Exploit Verification
    Tool->>Tool: Impact Analysis
    Tool->>Reports: Generate Reports

    Reports->>User: 4. Review findings
    Note over Reports: HTML, Markdown, JSON formats
```

## Component Details

### 1. Configuration (`config.yaml`)
- Central configuration file
- Controls all module behaviors
- Defines security boundaries
- Sets scan parameters

### 2. Reconnaissance (`recon.py`)
- Entry point for target analysis
- Performs initial information gathering
- Creates comprehensive target profile
- Outputs `ReconTarget` objects

### 3. Vulnerability Scanner (`scanner.py`)
- Multiple specialized plugins
- Rate-limited scanning
- Configurable scan depth
- Produces `Vulnerability` objects

### 4. Exploit Verification (`exploits.py`)
- Safe exploit attempts
- Proof-of-concept generation
- Built-in safety controls
- Creates `ExploitResult` objects

### 5. Post-Exploitation (`post_exploit.py`)
- Impact assessment
- Vulnerability chaining
- Risk scoring
- Generates `ImpactAnalysis` objects

### 6. Reporting (`report.py`)
- Multiple output formats
- Executive summaries
- Technical details
- Remediation guidance

## Usage Examples

### Basic Usage
```python
from bountybot import recon, scanner, exploits, post_exploit, report

# Initialize components
recon_scanner = recon.ReconScanner('config.yaml')
vuln_scanner = scanner.VulnerabilityScanner('config.yaml')
exploit_verifier = exploits.ExploitVerifier('config.yaml')
impact_analyzer = post_exploit.PostExploitAnalyzer('config.yaml')
report_gen = report.ReportGenerator('config.yaml')

# Run the workflow
target = await recon_scanner.scan_target('example.com')
vulnerabilities = await vuln_scanner.scan_target(target)

exploit_results = []
for vuln in vulnerabilities:
    result = await exploit_verifier.verify_vulnerability(vuln)
    exploit_results.append(result)

impact_analyses = []
for vuln, exploit in zip(vulnerabilities, exploit_results):
    analysis = impact_analyzer.analyze_vulnerability(vuln, exploit)
    impact_analyses.append(analysis)

# Generate reports
reports = report_gen.generate_report(
    'example.com',
    vulnerabilities,
    exploit_results,
    impact_analyses
)
```

### Command Line Usage
```bash
# Run a full scan
python -m bountybot scan --target example.com

# Generate only a report from existing data
python -m bountybot report --input scan_results.json

# Run specific modules
python -m bountybot recon --target example.com
python -m bountybot scan --recon-data recon_results.json
```

## Best Practices

1. **Configuration**
   - Always review and adjust risk budgets
   - Set appropriate rate limits
   - Configure authentication if needed
   - Define clear target scope

2. **Scanning**
   - Start with limited scope
   - Gradually increase scan depth
   - Monitor system resources
   - Review findings regularly

3. **Safety**
   - Never disable safety controls
   - Test in isolated environments first
   - Follow responsible disclosure
   - Document all actions

4. **Reporting**
   - Include all evidence
   - Provide clear remediation steps
   - Prioritize findings
   - Follow report templates 