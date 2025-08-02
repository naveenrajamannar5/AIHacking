# GitLab Bug Bounty Program Notes

## Project Overview
- Program: GitLab
- Platform: HackerOne
- Created: 2025-07-06
- Status: Active

## Scope
- gitlab.com
- *.gitlab.com

## Program Statistics (2024)
- Over $1 million awarded across 275 valid reports
- 1,440 total reports from 457 researchers
- Busiest month: July 2024 ($193,000 paid)

## Bounty Structure

### CVSS-Based Rewards
- Rewards are calculated using GitLab's CVSS Calculator
- Higher severity vulnerabilities receive higher rewards

### Special Cases
1. Non-CVSS Bounties:
   - Self-XSS: $100
   - Dangling DNS records: $712
   - Security documentation updates: $100
   - Information disclosure of unpatched issues: $500+

2. Data Leakage:
   - Customer names: $500
   - Customer names, emails, financial data: $1,000
   - Team member personal data: $100/person (max $500)
   - Customer tokens/credentials: Case-by-case basis

3. Token Disclosure:
   - Non-prod system: $500
   - Developer+ token (gitlab-com/gitlab-org): $1,000
   - Non-maintainer token: $7,500
   - Maintainer token: $15,000
   - Admin token: $35,000
   - Staging maintainer/admin token: $15,000

## Special Challenges
- 90-day focused challenges with bonus payouts
- Current challenge (as of 2024): Account takeover without user interaction ($50,000 bounty)

## Testing Guidelines
1. Availability Impact (DoS):
   - Must use 1k Reference Architecture
   - Requests below "test request per seconds rates"
   - 10+ seconds user-perceivable unavailability for A:H rating

2. Best Practices:
   - Clear reproduction steps
   - Detailed technical documentation
   - Impact assessment
   - Proof of concept where applicable

## Timeline
- 2025-07-06: Project initialized
- [ ] Initial reconnaissance
- [ ] Scope analysis
- [ ] Vulnerability scanning
- [ ] Manual testing

## Findings
<!-- Document vulnerabilities here -->

## Notes
1. Program actively rewards innovative approaches
2. Clear documentation and well-written reports are valued
3. Special attention to pipeline security and API access controls
4. Web IDE vulnerabilities are of particular interest
5. Focus on customer data protection and token security

## Resources
- [HackerOne Program Page](https://hackerone.com/gitlab)
- [CVSS Calculator](https://gitlab-com.gitlab.io/gl-security/product-security/appsec/cvss-calculator/)
- [Security Documentation](https://docs.gitlab.com/ee/security/)
