# Use Python 3.11 slim as base
FROM python:3.11-slim as python-base

# Python environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100 \
    POETRY_VERSION=1.7.1 \
    POETRY_HOME="/opt/poetry" \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1 \
    PYSETUP_PATH="/opt/pysetup" \
    VENV_PATH="/opt/pysetup/.venv"

ENV PATH="$POETRY_HOME/bin:$VENV_PATH/bin:$PATH"

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
        build-essential \
        nmap \
        git \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Copy only requirements to cache them in docker layer
WORKDIR $PYSETUP_PATH
COPY poetry.lock pyproject.toml ./

# Install runtime deps - uses $POETRY_VIRTUALENVS_IN_PROJECT internally
RUN poetry install --no-dev --no-root

# Install external security tools
RUN curl -sSL https://raw.githubusercontent.com/owasp/owasp-zap-api-python/master/scripts/install_zap.sh | bash \
    && curl -sSL https://raw.githubusercontent.com/projectdiscovery/subfinder/master/v2/cmd/subfinder/install.sh | bash \
    && curl -sSL https://raw.githubusercontent.com/sqlmapproject/sqlmap/master/sqlmap.py -o /usr/local/bin/sqlmap \
    && chmod +x /usr/local/bin/sqlmap

# Install Playwright browsers
RUN poetry run playwright install --with-deps chromium

# Copy application code
COPY . .

# Create necessary directories with correct permissions
RUN mkdir -p /bountybot/data /bountybot/reports /bountybot/wordlists \
    && chown -R nobody:nogroup /bountybot

# Switch to non-root user
USER nobody

# Set default command
ENTRYPOINT ["poetry", "run", "python", "-m", "bountybot"]
CMD ["--help"] 