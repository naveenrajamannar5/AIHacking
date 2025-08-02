# bountybot — Operational Workflow

> **Purpose:**  
> This guide shows _how_ to use bountybot in real life—day-to-day on your laptop, and inside CI/CD.  
> It complements the high-level **architecture.md** and the installation steps in **README.md**.

## 0. Prerequisites (once per workstation)

| Item | Command / Action |
|------|------------------|
| Python ≥ 3.9            | `pyenv install 3.11 && pyenv local 3.11` |
| Poetry                  | `curl -sSL https://install.python-poetry.org \| python3 -` |
| Virtual-env             | `poetry config virtualenvs.in-project true` |
| Install deps            | `poetry install` |
| Pre-commit hooks        | `poetry run pre-commit install` |
| OpenAI key             | `cp .env.example .env` → paste `OPENAI_API_KEY=` value |
| Smoke-test the key     | `poetry run python scripts/test_openai.py` → should print **pong** |
| External binaries      | `./scripts/install_tools.sh` _(installs amass, subfinder, nmap, sqlmap, ZAP, Burp CLI, Playwright browsers)_ |

Once that works, create a **baseline Git commit** so your local changes are tracked.

## 1. GitLab Setup

1. Fork the repository in GitLab
2. Clone your fork:
   ```bash
   git clone https://gitlab.com/your-username/bountybot.git
   cd bountybot
   git remote add upstream https://gitlab.com/original-org/bountybot.git
   ```
3. Configure GitLab CI/CD variables:
   - Settings → CI/CD → Variables
   - Add `OPENAI_API_KEY`
   - Add `DOCKER_AUTH_CONFIG` for container registry
   - Add any other sensitive credentials

## 2. Development Workflow

1. **Start from an Issue**
   ```bash
   # Create feature branch
   git checkout -b feature/123-add-nmap-scan
   ```

2. **Local Development**
   ```bash
   # Start services
   docker-compose up -d
   
   # Run tests
   poetry run pytest
   
   # Format code
   poetry run black .
   poetry run isort .
   ```

3. **Create Merge Request**
   - Push changes
   - Create MR in GitLab UI
   - Fill out MR template
   - Link to issue
   - Request review

## 3. Running Bug Bounty Scans

### Evaluate a Program
```bash
poetry run python scripts/eval_program.py https://hackerone.com/acme
```

### Full Scan
```bash
# Configure targets in config.yaml first
poetry run python scripts/bountybot.py full --confirm-high-risk
```

### Individual Phases
```bash
# Just recon
poetry run python scripts/bountybot.py recon

# Just scanning
poetry run python scripts/bountybot.py scan --skip-recon

# Generate report
poetry run python scripts/bountybot.py report
```

## 4. CI/CD Pipeline

The pipeline runs automatically on:
- Every push to a branch
- Every merge request
- Nightly for scheduled recon

Stages:
1. **Test**: Lint, format check, pytest
2. **Build**: Create Docker image
3. **Deploy**: Run nightly recon (scheduled only)

## 5. Monitoring & Maintenance

1. **Check Telemetry**
   ```bash
   poetry run python scripts/telemetry_report.py
   ```

2. **Update Dependencies**
   ```bash
   poetry update
   ```

3. **Review Security Scans**
   - GitLab Security Dashboard
   - Dependencies
   - Container scans

## 6. Troubleshooting

1. **Reset Environment**
   ```bash
   docker-compose down -v
   poetry env remove python
   poetry install
   ```

2. **Debug Mode**
   ```bash
   export BOUNTYBOT_DEBUG=1
   poetry run python scripts/bountybot.py ...
   ```

3. **Logs**
   ```bash
   docker-compose logs -f
   tail -f bountybot/data/debug.log
   ```
