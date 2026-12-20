# Security Policy

AAPP-MART (AI-Powered Autonomous Attack Path Prediction & Multi-Agent Red Team Simulation Engine) values responsible disclosure and safe, ethical security research.  
This document outlines the security policy for reporting vulnerabilities, response expectations, and legal guidance.

## Reporting a Vulnerability

If you discover a security vulnerability in AAPP-MART, please report it responsibly.

Preferred method:

- Open a [private GitHub Security Advisory](https://github.com/secwexen/aapp-mart/security/advisories/new).

> [!IMPORTANT]
> Do **not disclose security issues publicly** until a fix or mitigation has been released.

## Response Expectations

- Initial response: We aim to respond within 24 bussiens hours
- Fix or mitigation: as soon as reasonably possible
- Security issues will be tracked via a ticket system or CVE where applicable
- Coordinated disclosure will be handled in collaboration with the reporter

## CVE Process

Where applicable, security vulnerabilities may be assigned a **CVE (Common Vulnerabilities and Exposures)** identifier.
We will coordinate with the reporter to request and publish CVEs for confirmed issues, ensuring transparency and industry-standard tracking.

## Supported Versions

The project is currently in pre-release. Security fixes are prioritized for the `main` branch and the latest published release. Older pre-release releases may not receive backported fixes.

| Version        | Supported                              |
| -------------- | -------------------------------------- |
| Latest release | Yes                                    |
| `main` branch  | Yes                                    |
| Older versions | No, unless maintainers state otherwise |

Use the exact version and commit from `git describe --tags --always` in reports.

## Guidelines

When submitting a security report, please include the following:

- Software version: The version of AAPP-MART affected
- Environment: OS, Python version, dependencies  
- Steps to reproduce: Detailed instructions
- Observed behavior: What happens when the vulnerability occurs
- Expected behavior: What should happen
- Supporting evidence: Logs, screenshots, or proof-of-concept code
- Additional context: Any other relevant information such as timing, frequency, or impact assessment

## Legal Notice

Unauthorized testing or exploitation may violate applicable laws and regulations. Ensure you have explicit permission before performing any security testing.

AAPP-MART, its authors, and contributors assume no responsibility or liability for any misuse, damage, or legal consequences arising from the use of this software.
Users are solely responsible for ensuring compliance with all applicable laws, regulations, and organizational policies.

## Credits

We appreciate responsible disclosure and will acknowledge reporters when appropriate.
