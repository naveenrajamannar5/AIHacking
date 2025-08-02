# Configuration Guide

This document describes all available configuration options in the `config.yaml` file.

## OpenAI Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `api_key` | OpenAI API key (from env var) | Required |
| `model` | GPT model to use | gpt-3.5-turbo |
| `max_tokens` | Maximum tokens per request | 2000 |
| `temperature` | Model creativity (0.0-1.0) | 0.7 |
| `timeout` | API request timeout (seconds) | 30 |
| `retry.max_attempts` | Maximum retry attempts | 3 |
| `retry.backoff_factor` | Exponential backoff factor | 2 |

## Risk Budget Controls

| Option | Description | Default |
|--------|-------------|---------|
| `max_requests_per_second` | Rate limiting for requests | 10 |
| `max_concurrent_scans` | Maximum parallel scans | 3 |
| `severity_thresholds` | Confidence thresholds per severity | Various |
| `resource_limits` | System resource usage limits | Various |
| `auto_stop_triggers` | Conditions that trigger scan stop | Various |

### Severity Thresholds
- `critical`: 90% confidence required
- `high`: 80% confidence required
- `medium`: 70% confidence required
- `low`: 60% confidence required

### Resource Limits
- `max_memory_mb`: 1024MB per scan
- `max_cpu_percent`: 75% CPU usage
- `max_scan_duration`: 3600 seconds (1 hour)

### Auto-Stop Triggers
- `max_critical_findings`: Stop after 5 critical findings
- `max_high_findings`: Stop after 10 high severity findings
- `error_rate_threshold`: Stop if error rate exceeds 20%

## Target Scope Definition

| Option | Description |
|--------|-------------|
| `target_urls` | Target domain patterns and exclusions |
| `allowed_methods` | Allowed HTTP methods |
| `authentication` | Authentication configuration |
| `sensitive_endpoints` | Special handling for sensitive paths |
| `blacklist` | Never scan these patterns |

### Authentication Options
- `enabled`: Enable/disable auth
- `auth_type`: bearer, basic, or oauth2
- `token_header`: Header name for token
- `token_prefix`: Token prefix (e.g., "Bearer")

### Sensitive Endpoints
Each endpoint can have:
- `pattern`: URL pattern to match
- `extra_validation`: Enable additional checks
- `rate_limit`: Custom rate limit

## Scanner Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `user_agent` | Custom user agent string | AIHacking-Scanner/1.0 |
| `timeout` | Connection and read timeouts | Various |
| `headers` | Default request headers | Various |
| `proxy` | Proxy configuration | Disabled |
| `tls` | TLS/SSL settings | Various |
| `plugins` | Plugin management | Various |
| `reporting` | Report generation settings | Various |
| `cache` | Response caching settings | Enabled |

### Proxy Configuration
- `enabled`: Enable/disable proxy
- `http`: HTTP proxy URL
- `https`: HTTPS proxy URL
- `bypass`: List of hosts to bypass proxy

### TLS Settings
- `verify`: Verify SSL certificates
- `min_version`: Minimum TLS version

### Plugin Management
- `enabled`: List of active plugins
- `disabled`: List of disabled plugins

### Reporting Options
- `format`: Report format (json)
- `output_dir`: Report output directory
- `include_evidence`: Include request/response
- `redact_sensitive`: Redact sensitive data

### Cache Settings
- `enabled`: Enable/disable caching
- `max_size_mb`: Maximum cache size
- `ttl_seconds`: Cache TTL 