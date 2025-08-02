# Example: Testing HackerOne Public UI

This example demonstrates how to use AIHacking to test HackerOne's public UI interface while staying within their program scope and security guidelines.

## 1. Initial Configuration

First, create a configuration file for the HackerOne test:

```yaml
# config.yaml
target:
  domain: hackerone.com
  scope:
    included_domains:
      - "*.hackerone.com"
    excluded_domains:
      - "api.hackerone.com"  # Typically requires authentication
      - "hackbot.com"
      - "*.hackbot.com"
    paths:
      - "/ui*"
      - "/teams*"
    excluded_paths:
      - "*/admin*"
      - "*/internal*"
  
  risk_budget:
    max_requests_per_second: 2
    max_concurrent_requests: 5
    total_request_limit: 1000
    
  authentication:
    required: false  # Testing public UI only
    
  scan_options:
    passive_only: true  # Start with passive scanning
    screenshots: true
    tech_detection: true
    
  safety_controls:
    prevent_form_submission: true
    prevent_state_changes: true
    respect_robots_txt: true
```

## 2. Detailed Workflow Diagrams

### Step-by-Step Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Recon
    participant Scanner
    participant Safety
    participant Report

    User->>Config: 1. Setup config.yaml
    Note over Config: Configure:<br/>- Target domains<br/>- Rate limits<br/>- Safety controls<br/>- Scan options

    User->>Recon: 2. Start Reconnaissance
    activate Recon
    Recon->>Safety: Check scope
    Safety-->>Recon: Scope validated
    Recon->>Recon: DNS enumeration
    Recon->>Recon: Subdomain discovery
    Recon->>Recon: Tech detection
    Note over Recon: Discover:<br/>- Public endpoints<br/>- UI components<br/>- Tech stack
    Recon-->>User: recon_results.json
    deactivate Recon

    User->>Scanner: 3. Initialize Scanner
    activate Scanner
    Scanner->>Safety: Validate rate limits
    Safety-->>Scanner: Limits configured
    Scanner->>Scanner: Load plugins
    Note over Scanner: Configure:<br/>- Passive mode<br/>- Screenshot capture<br/>- Safe testing

    Scanner->>HackerOne: 4. Passive Scanning
    Note over HackerOne: Test targets:<br/>- /ui endpoints<br/>- /teams pages<br/>- Public routes
    HackerOne-->>Scanner: Response data
    Scanner->>Scanner: Analyze responses
    Scanner-->>User: scan_results.json
    deactivate Scanner

    User->>Report: 5. Generate Report
    activate Report
    Report->>Report: Process findings
    Note over Report: Include:<br/>- Tech stack<br/>- UI structure<br/>- Security headers<br/>- Screenshots
    Report-->>User: final_report.{html,md,json}
    deactivate Report

    Note over User: 6. Review & Document
    Note over User: Verify:<br/>- No state changes<br/>- Clean test data<br/>- Archive evidence
```

### Testing Phase Workflow

```mermaid
sequenceDiagram
    participant User
    participant AIHacking
    participant Safety
    participant Target
    participant Evidence

    rect rgb(200, 220, 240)
    Note over User,Evidence: Phase 1: Setup & Configuration
    User->>AIHacking: Configure target scope
    User->>AIHacking: Set rate limits
    User->>AIHacking: Define safety controls
    end

    rect rgb(220, 240, 220)
    Note over User,Evidence: Phase 2: Reconnaissance
    AIHacking->>Safety: Validate scope
    Safety-->>AIHacking: Scope confirmed
    AIHacking->>Target: DNS enumeration
    AIHacking->>Target: Discover subdomains
    AIHacking->>Target: Map UI routes
    AIHacking->>Evidence: Save recon data
    end

    rect rgb(240, 220, 220)
    Note over User,Evidence: Phase 3: Passive Analysis
    AIHacking->>Target: Analyze UI structure
    Note over AIHacking: Detect:<br/>- React components<br/>- Redux store<br/>- API endpoints
    AIHacking->>Safety: Check rate limits
    Safety-->>AIHacking: Within limits
    AIHacking->>Evidence: Document findings
    end

    rect rgb(240, 240, 220)
    Note over User,Evidence: Phase 4: Safe Testing
    AIHacking->>Target: Test public endpoints
    Note over AIHacking: Verify:<br/>- No state changes<br/>- GET requests only<br/>- Respect robots.txt
    AIHacking->>Evidence: Capture screenshots
    AIHacking->>Evidence: Log responses
    end

    rect rgb(220, 240, 240)
    Note over User,Evidence: Phase 5: Reporting
    AIHacking->>Evidence: Compile findings
    AIHacking->>Evidence: Generate diagrams
    AIHacking->>User: Present report
    Note over User: Review:<br/>- Security headers<br/>- UI components<br/>- Tech stack<br/>- Endpoints
    end
```

## 3. Running the Workflow

```bash
# 1. Start with reconnaissance
python -m bountybot recon --config config.yaml --target hackerone.com

# 2. Review findings and adjust scope
python -m bountybot scope --input recon_results.json

# 3. Run passive scan
python -m bountybot scan --passive-only --input recon_results.json

# 4. Generate and review report
python -m bountybot report --input scan_results.json
```

## 4. Example Workflow Steps

```mermaid
sequenceDiagram
    participant User
    participant AIHacking
    participant HackerOne
    participant Report

    User->>AIHacking: Configure target scope
    Note over AIHacking: Load config.yaml
    
    AIHacking->>HackerOne: Passive reconnaissance
    Note over AIHacking: Discover public endpoints
    Note over AIHacking: Detect technologies
    Note over AIHacking: Map UI components
    
    AIHacking->>HackerOne: Analyze UI structure
    Note over AIHacking: Check for common patterns
    Note over AIHacking: Identify user flows
    Note over AIHacking: Map state transitions
    
    AIHacking->>HackerOne: Safe scanning
    Note over AIHacking: Respect rate limits
    Note over AIHacking: No state changes
    Note over AIHacking: Document findings
    
    AIHacking->>Report: Generate documentation
    Report->>User: Present findings
```

## 5. Sample Findings

The tool might identify:

1. **Technology Stack**
   ```json
   {
     "frontend": {
       "framework": "React",
       "state_management": "Redux",
       "ui_components": "Custom Design System"
     },
     "security_headers": {
       "content_security_policy": "present",
       "x_frame_options": "DENY",
       "x_xss_protection": "1; mode=block"
     }
   }
   ```

2. **UI Components**
   ```json
   {
     "public_routes": [
       "/ui",
       "/teams",
       "/hacktivity"
     ],
     "interactive_elements": {
       "forms": ["search", "filter"],
       "buttons": ["sort", "filter", "pagination"],
       "dynamic_content": ["program_cards", "leaderboard"]
     }
   }
   ```

## 6. Safety Measures

The tool implements several safety measures for this test:

1. **Rate Limiting**
   - Maximum 2 requests per second
   - 5 concurrent requests maximum
   - Total request cap of 1000

2. **Scope Control**
   - Only tests public UI endpoints
   - Excludes administrative paths
   - Respects robots.txt

3. **Safe Testing**
   - No form submissions
   - No state changes
   - Passive scanning only
   - Screenshot capture for documentation

## 7. Report Generation

The final report includes:

1. **Overview**
   - Tested components
   - Scope boundaries
   - Testing methodology

2. **Findings**
   - UI structure
   - Technology stack
   - Security headers
   - Public endpoints

3. **Documentation**
   - Screenshots
   - Component map
   - Data flow diagrams
   - Test coverage

## 8. Best Practices

1. **Before Testing**
   - Review HackerOne's security policy
   - Verify scope boundaries
   - Set appropriate rate limits
   - Test from dedicated IP

2. **During Testing**
   - Monitor request rates
   - Review logs regularly
   - Document all actions
   - Save evidence safely

3. **After Testing**
   - Clean up test data
   - Verify no state changes
   - Archive evidence
   - Prepare report

## 9. Common Issues to Watch

1. **Rate Limiting**
   ```python
   # Example rate limit configuration
   rate_limits = {
       "global": "2/second",
       "endpoint": "1/second",
       "ip_based": "1000/hour"
   }
   ```

2. **Scope Boundaries**
   ```python
   # Example scope validation
   def validate_url(url):
       return (
           url.startswith("https://hackerone.com/ui") or
           url.startswith("https://hackerone.com/teams")
       ) and not any(
           excluded in url 
           for excluded in ["admin", "internal", "api"]
       )
   ```

3. **Safe Testing**
   ```python
   # Example safety check
   def is_safe_operation(request):
       return (
           request.method in ["GET", "HEAD"] and
           not request.has_body and
           "Content-Type" not in request.headers
       )
   ```

Remember to always:
- Stay within scope
- Respect rate limits
- Document everything
- Test safely
- Report responsibly 