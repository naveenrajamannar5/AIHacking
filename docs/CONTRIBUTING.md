# Contributing to AIHacking

First off, thank you for considering contributing to AIHacking! We welcome contributions from everyone, whether it's a bug report, feature request, documentation improvement, or code contribution.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Pull Request Process](#pull-request-process)
- [Style Guide](#style-guide)
- [Documentation](#documentation)
- [Security](#security)

## Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

## Development Setup

1. Fork the repository and clone your fork:
   ```bash
   git clone https://github.com/your-username/AIHacking.git
   cd AIHacking
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   .\venv\Scripts\activate  # Windows
   ```

3. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

4. Install pre-commit hooks:
   ```bash
   pre-commit install
   ```

5. Copy example configuration:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## Making Changes

1. Create a new branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes:
   - Follow the [style guide](#style-guide)
   - Add tests for new functionality
   - Update documentation as needed

3. Commit your changes:
   ```bash
   git add .
   git commit -m "feat: Add new feature"
   ```
   
   Follow [Conventional Commits](https://www.conventionalcommits.org/) format:
   - `feat:` New features
   - `fix:` Bug fixes
   - `docs:` Documentation changes
   - `test:` Test changes
   - `refactor:` Code refactoring
   - `style:` Code style changes
   - `chore:` Maintenance tasks

4. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

## Testing

1. Run the test suite:
   ```bash
   pytest
   ```

2. Run with coverage:
   ```bash
   pytest --cov=bountybot tests/
   ```

3. Run specific test categories:
   ```bash
   pytest tests/test_recon.py  # Test recon module
   pytest tests/test_scanner.py  # Test scanner module
   ```

4. Test requirements:
   - All tests must pass
   - Maintain or improve coverage
   - Include both unit and integration tests
   - Mock external services
   - Test edge cases

## Pull Request Process

1. Update the README.md with details of changes if applicable
2. Update the documentation with any new features or changes
3. Ensure all tests pass and coverage is maintained
4. Link any relevant issues
5. Get approval from maintainers
6. Squash commits if requested

## Style Guide

### Python Code Style

- Follow PEP 8
- Use type hints
- Maximum line length: 88 characters
- Use docstrings (Google style)
- Sort imports with isort
- Format code with Black

Example:
```python
from typing import List, Optional

def process_data(data: List[str], limit: Optional[int] = None) -> dict:
    """Process input data and return results.

    Args:
        data: List of strings to process
        limit: Optional limit on processed items

    Returns:
        Dict containing processed results
    """
    result = {}
    for item in data[:limit]:
        result[item] = len(item)
    return result
```

### Documentation Style

- Use Markdown for documentation
- Include code examples
- Keep line length under 80 characters
- Use section headers
- Include usage examples
- Document exceptions and edge cases

### Commit Messages

```
<type>(<scope>): <subject>

<body>

<footer>
```

Example:
```
feat(scanner): Add Burp Suite integration

- Add BurpClient class for API interaction
- Implement passive and active scanning
- Add configuration options
- Update documentation

Closes #123
```

## Documentation

When adding or modifying features:

1. Update relevant documentation files
2. Add docstrings to new functions/classes
3. Include example usage
4. Document configuration options
5. Update architecture diagrams if needed
6. Add error handling documentation

## Security

### Reporting Security Issues

- Do NOT report security vulnerabilities through public GitHub issues
- Email security concerns to the maintainers
- Include detailed description and reproduction steps
- Allow time for response before disclosure

### Security Best Practices

- Never commit API keys or credentials
- Use environment variables for sensitive data
- Validate all inputs
- Follow secure coding guidelines
- Test for common vulnerabilities
- Use safe defaults

## Getting Help

- Join our [Discord/Slack] community
- Check existing issues and discussions
- Read the documentation
- Ask questions in discussions
- Tag maintainers if needed

## Recognition

Contributors will be:
- Added to CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation
- Given recognition in announcements

Thank you for contributing to AIHacking! 🎉 