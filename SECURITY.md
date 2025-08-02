# Security Policy

## Supported Versions

We release patches for security vulnerabilities for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.x.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability within AIHacking, please follow these steps:

1. **DO NOT** disclose the vulnerability publicly.
2. Send a detailed report to our security team at [security@example.com](mailto:security@example.com).
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

### What to expect:

- Acknowledgment of your report within 24 hours
- Regular updates on our progress
- Full credit for your discovery (unless you prefer to remain anonymous)
- Notification when the vulnerability is fixed

## Security Measures

AIHacking implements several security measures:

### Automated Security Checks

Our CI/CD pipeline includes:
- SAST (Static Application Security Testing)
- Dependency vulnerability scanning
- Secret detection
- License compliance checking
- Regular security audits

### Development Practices

- All code changes undergo security review
- Regular dependency updates
- Comprehensive test coverage
- Input validation and sanitization
- Secure default configurations

### Runtime Security

- Rate limiting
- Input validation
- Safe payload generation
- Scope validation
- Audit logging
- Resource usage monitoring

## Security Dependencies

AIHacking uses several security-focused tools:

- `safety` for Python dependency scanning
- `bandit` for Python security linting
- `detect-secrets` for secret detection
- `semgrep` for security pattern matching

## Responsible Disclosure

We kindly ask security researchers to:

1. Allow us reasonable time to respond and fix issues
2. Avoid accessing or modifying user data
3. Act in good faith to avoid privacy violations
4. Not perform actions that could impact service availability

## Bug Bounty Program

While we don't currently run an official bug bounty program, we deeply appreciate responsible security research and disclosure. We will acknowledge all researchers who report valid security issues in our release notes and security advisories.

## Preferred Languages

We prefer all communications to be in English.

## Safe Harbor

We support safe harbor for security researchers who:

- Make a good faith effort to avoid privacy violations, destruction of data, and interruption or degradation of our services
- Only interact with accounts you own or with explicit permission of the account holder
- Do not exploit a security issue you discover for any reason other than testing
- Report any vulnerability you've discovered promptly
- Do not use automated tools to find vulnerabilities
- Do not violate any other applicable laws or regulations

## Security Controls

AIHacking implements several security controls to protect both the tool and its users:

### 1. Rate Limiting
- API request throttling
- Connection pooling
- Automatic backoff mechanisms

### 2. Input Validation
- Strict parameter validation
- Safe defaults
- Type checking
- Input sanitization

### 3. Scope Control
- Target validation
- Domain verification
- IP range checks
- Exclusion list support

### 4. Risk Management
- Risk budgeting system
- Safety thresholds
- Automatic kill switches
- Rollback capabilities

### 5. Authentication & Authorization
- API key management
- Role-based access
- Session handling
- Token validation

### 6. Logging & Monitoring
- Audit logging
- Error tracking
- Activity monitoring
- Alert systems

### 7. Data Protection
- Secure storage
- Data encryption
- Safe cleanup
- Access controls

## Best Practices for Users

1. **API Key Security**
   - Never commit API keys
   - Use environment variables
   - Rotate keys regularly
   - Monitor usage

2. **Target Scope**
   - Always define scope
   - Use allowlists
   - Set clear boundaries
   - Document exceptions

3. **Risk Management**
   - Set risk budgets
   - Monitor thresholds
   - Review logs
   - Test incrementally

4. **Testing Environment**
   - Use isolated environments
   - Test with dummy data
   - Monitor resource usage
   - Clean up after tests

5. **Reporting**
   - Secure evidence storage
   - Clear documentation
   - Proper redaction
   - Safe transmission

## Security Update Process

1. The security team receives a security report
2. The team verifies and validates the issue
3. A fix is developed and tested
4. A new version is released
5. Users are notified through our channels

## Disclosure Policy

1. Security report received and acknowledged
2. Internal investigation and validation
3. Fix developed and tested
4. Release scheduled with stakeholders
5. Public disclosure after release

## Comments on this Policy

If you have suggestions on how this process could be improved, please submit a pull request. 