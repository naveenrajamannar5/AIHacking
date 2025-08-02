# GitLab Account Requirements for Bug Bounty Testing

## Account Tiers

### 1. Free Tier
- Cost: Free
- Limitations:
  - 5 users per namespace (private groups only)
  - 400 CI/CD minutes per month
  - 10GB storage
  - Basic features only
- Best for:
  - Initial testing of basic functionality
  - Public projects
  - Individual testing

### 2. Premium Tier
- Cost: $29 per user/month
- Features:
  - All Free features
  - Advanced CI/CD
  - Advanced security features
  - Code review workflows
  - 10,000 CI/CD minutes
  - 50GB storage
- Best for:
  - Testing advanced features
  - CI/CD pipeline security
  - Access control testing

### 3. Ultimate Tier
- Cost: Contact sales
- Features:
  - All Premium features
  - Advanced security testing
  - Compliance features
  - Portfolio management
  - 50,000 CI/CD minutes
  - 250GB storage
- Best for:
  - Testing security features
  - Compliance controls
  - Enterprise features

## Required Test Accounts

For comprehensive bug bounty testing, we need:

### Primary Testing Accounts
1. Free Account (2 accounts)
   - Purpose: Basic functionality testing
   - Features to test:
     - Repository management
     - Basic CI/CD
     - Issue tracking
     - Basic security features

2. Premium Account (1 account) - Requires special access request
   - Purpose: Advanced feature testing
   - Features to test:
     - Advanced CI/CD
     - Protected environments
     - Advanced permissions
     - Group management

3. Ultimate Account (1 account) - Requires special access request
   - Purpose: Security feature testing
   - Features to test:
     - SAST/DAST
     - Container scanning
     - Dependency scanning
     - Compliance features

### Account Creation Guidelines

1. Account Naming Convention:
   ```
   Format: bbh_[tier]_[number]
   Example: bbh_free_01, bbh_premium_01
   ```

2. Email Requirements:
   - Use dedicated testing email addresses
   - Enable 2FA for all accounts
   - Document all credentials securely

3. Organization Setup:
   - Create separate groups for each test scenario
   - Use descriptive project names
   - Document access levels and permissions

4. Testing Projects:
   - Create at least one public and one private project per account
   - Set up CI/CD pipelines in test projects
   - Configure necessary integrations

## Access Request Process

### For Premium/Ultimate Features:
1. Submit request through HackerOne program
2. Provide justification for needed features
3. Wait for approval (typically 1-2 business days)
4. Follow provided instructions for access

### Documentation Requirements:
1. Keep detailed records of:
   - Account credentials (secure storage)
   - Created projects and groups
   - Test cases and scenarios
   - Feature access levels
   - Any issues encountered

## Security Considerations

1. Account Security:
   - Enable 2FA for all accounts
   - Use strong, unique passwords
   - Regularly rotate credentials
   - Monitor account activity

2. Testing Boundaries:
   - Stay within scope
   - Document all test actions
   - Report security issues immediately
   - Follow responsible disclosure

3. Data Management:
   - Use only test data
   - No sensitive/PII data
   - Regular cleanup of test artifacts
   - Document data usage

## Resources
- [GitLab Pricing](https://about.gitlab.com/pricing/)
- [Feature Comparison](https://about.gitlab.com/pricing/feature-comparison/)
- [GitLab Documentation](https://docs.gitlab.com/)
- [Bug Bounty Program](https://hackerone.com/gitlab) 