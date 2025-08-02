# AIHacking Architecture

This document describes the architecture and design principles of the AIHacking bug bounty automation tool.

## System Overview

AIHacking is designed as a modular system with clear separation of concerns and well-defined interfaces between components. The system uses AI throughout the pipeline to enhance decision-making and automate complex tasks.

### Architecture Diagram

```mermaid
graph TD
    subgraph Input
        A[Configuration] --> B[CLI Interface]
        Z[Target Input] --> B
    end

    subgraph Core Modules
        B --> C[Recon Module]
        C --> D[Scanner Module]
        D --> E[Exploits Module]
        E --> F[Post-Exploit Module]
        F --> G[Report Module]
    end

    subgraph AI Integration
        H[OpenAI API] --> C
        H --> D
        H --> E
        H --> F
        H --> G
    end

    subgraph Safety Controls
        I[Kill Switch] --> B
        J[Budget Guard] --> H
        K[Risk Assessment] --> E
    end

    subgraph Telemetry
        C --> L[Metrics Collection]
        D --> L
        E --> L
        F --> L
        G --> L
        L --> M[Usage Dashboard]
    end
```

## Core Components

### 1. CLI Interface (`scripts/bountybot.py`)
- Command-line interface using Typer
- Phase control (skip/only specific phases)
- Global kill switch
- Progress tracking
- Error handling

### 2. Recon Module (`bountybot/recon.py`)
- Domain enumeration
- WHOIS lookup
- Certificate transparency
- GitHub dorks
- Asset discovery
- AI-enhanced scope analysis

### 3. Scanner Module (`bountybot/scanner.py`)
- Integration with:
  - OWASP ZAP
  - Burp Suite
  - SQLMap
- Vulnerability detection
- AI-powered severity assessment
- Rate limiting and scope validation

### 4. Exploits Module (`bountybot/exploits.py`)
- Specialized exploit classes:
  - SQLiExploit
  - XSSExploit
  - SSRFExploit
  - IDORExploit
- AI-guided payload generation
- Safe exploitation practices
- Evidence collection

### 5. Post-Exploit Module (`bountybot/post_exploit.py`)
- Evidence management
- Cleanup verification
- Impact analysis
- AI-guided cleanup steps

### 6. Report Module (`bountybot/report.py`)
- Data aggregation
- AI-enhanced analysis
- Markdown/PDF generation
- Remediation recommendations

## Safety Mechanisms

### Kill Switch
- Global interrupt handler
- Safe shutdown of operations
- Resource cleanup
- State preservation

### Budget Guard
- Daily OpenAI token limits
- Cost tracking
- Usage optimization
- Budget enforcement

### Risk Assessment
- Operation validation
- Scope checking
- Rate limiting
- Evidence preservation

## Data Flow

1. **Configuration Loading**
   ```yaml
   config.yaml
   ├── openai:
   │   └── model: gpt-4
   ├── risk_budget:
   │   ├── daily_request_cap: 5000
   │   └── high_risk_confirm: true
   └── scope:
       ├── targets: [...]
       └── out_of_scope: [...]
   ```

2. **Phase Results**
   ```
   data/
   ├── recon.json         # Reconnaissance findings
   ├── scan_results.json  # Vulnerability scan results
   ├── exploit_log.json   # Exploitation attempts
   ├── cleanup.json       # Cleanup actions
   └── reports/           # Generated reports
   ```

## AI Integration

### OpenAI Usage
- System prompts for each module
- Function calling for structured output
- Cost-aware token usage
- Fallback mechanisms

### Decision Points
1. Recon: Scope analysis and prioritization
2. Scanning: Vulnerability assessment
3. Exploitation: Payload generation
4. Post-Exploit: Cleanup planning
5. Reporting: Impact analysis

## Plugin System

### Extension Points
```python
class ReconPlugin(BasePlugin):
    def scan(self, target: str) -> List[Finding]:
        pass

class ScannerPlugin(BasePlugin):
    def scan(self, target: str) -> List[Vulnerability]:
        pass

class ExploitPlugin(BasePlugin):
    def exploit(self, vuln: Vulnerability) -> ExploitResult:
        pass
```

### Plugin Discovery
- Dynamic loading from plugins/
- Configuration-based enabling
- Version compatibility check
- Safe execution environment

## Telemetry System

### Metrics Collection
- HTTP requests
- OpenAI tokens
- Scan durations
- Success rates
- Error tracking

### Data Storage
- Local JSON files
- Optional remote backend
- Privacy-preserving
- Aggregated statistics

## Error Handling

### Hierarchy
```python
class AIHackingError(Exception):
    pass

class ConfigError(AIHackingError):
    pass

class BudgetError(AIHackingError):
    pass

class ScopeError(AIHackingError):
    pass
```

### Recovery Mechanisms
- Graceful degradation
- State preservation
- Cleanup on failure
- Error reporting

## Future Considerations

### Scalability
- Parallel scanning
- Distributed operations
- Resource pooling
- Load balancing

### Integration
- CI/CD pipelines
- Bug bounty platforms
- Security tools
- Reporting systems

### Enhancement
- New AI models
- Additional tools
- Custom plugins
- UI/Dashboard 