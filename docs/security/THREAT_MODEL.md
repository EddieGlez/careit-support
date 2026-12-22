
# CareIT Support — Threat Model

## 1. Purpose

This document identifies security threats, trust
boundaries, protected assets, and planned mitigations
for the CareIT Support application.

CareIT Support is an independent healthcare IT
operations portfolio application using fictional data.

## 2. Security Baseline

- Development phase: 9.6.1
- Passing automated tests: 678
- Backend statement coverage: 85.65%
- Authentication and authorization: implemented
- Portfolio demo access: implemented
- Production deployment: pending

## 3. Scope

The security assessment covers:

- Flask application and REST API
- Browser-based frontend
- Authentication and session management
- Role-based authorization
- MySQL database
- OpenAI API integration
- Portfolio demonstration access
- Environment-based configuration
- Third-party dependencies
- Production hosting infrastructure

## 4. Actors

### Administrator

Authorized to manage incident records and generate
AI-assisted analysis.

### Analyst

Authorized to create and update incident records
and generate AI analysis, but not delete records.

### Viewer

Authorized to access read-only application features.

### Portfolio Demo Visitor

Credential-free access to restricted viewer features
using a dedicated demonstration session.

### External Attacker

An untrusted party attempting unauthorized access,
resource abuse, or information disclosure.

## 5. Protected Assets

- Flask secret key
- Database credentials
- OpenAI API credentials
- User accounts and password hashes
- Authentication session cookies
- Incident data and analytical results
- Application availability
- AI usage budget
- Source code and deployment configuration

## 6. Trust Boundaries

1. Public internet to the hosting and application layer.
2. Flask application to the MySQL database.
3. Flask application to the external OpenAI API.
4. User-controlled input to server-side processing.
5. AI-generated content to application rendering.

All client-provided data is treated as untrusted.

## 7. Architecture

```mermaid
flowchart TD
    A[Public Internet] --> B[HTTPS Hosting Layer]
    B --> C[Flask Application]
    C --> D[Authentication]
    D --> E[Authorization]
    E --> F[Protected Application Services]
    F --> G[(MySQL Database)]
    F --> H[OpenAI API]
    F --> I[Reporting and Analytics]
```

## 8. Threat Modeling Methodology

The project uses STRIDE:

- Spoofing
- Tampering
- Repudiation
- Information disclosure
- Denial of service
- Elevation of privilege

Risks are scored using likelihood multiplied by
impact, each ranging from 1 to 5.

| Score | Classification |
|---|---|
| 1-4 | Low |
| 5-9 | Moderate |
| 10-16 | High |
| 17-25 | Critical |

Scores are qualitative planning estimates.

## 9. Threat Register

| ID | Threat | Likelihood | Impact | Score | Mitigation stage |
|---|---|---:|---:|---:|---|
| SEC-001 | Cross-site request forgery | 4 | 5 | 20 | 9.6.2 |
| SEC-002 | Brute-force login attempts | 5 | 4 | 20 | 9.6.3 |
| SEC-003 | Credential stuffing | 4 | 5 | 20 | 9.6.3 |
| SEC-004 | Demo request flooding | 4 | 4 | 16 | 9.6.3 |
| SEC-005 | Excessive AI usage | 4 | 5 | 20 | 9.6.4 |
| SEC-006 | API resource exhaustion | 4 | 4 | 16 | 9.6.4 |
| SEC-007 | Oversized requests | 4 | 4 | 16 | 9.6.5 |
| SEC-008 | Cross-site scripting | 3 | 5 | 15 | 9.6.6 |
| SEC-009 | Clickjacking | 3 | 3 | 9 | 9.6.6 |
| SEC-010 | Session theft and replay | 3 | 5 | 15 | 9.6.7 |
| SEC-011 | Offline password cracking | 2 | 5 | 10 | 9.6.8 |
| SEC-012 | Insufficient security logging | 4 | 4 | 16 | 9.7 |
| SEC-013 | Vulnerable dependencies | 3 | 4 | 12 | 9.9 |
| SEC-014 | Production misconfiguration | 3 | 5 | 15 | 10 |
| SEC-015 | AI prompt injection | 3 | 4 | 12 | 9.6.4 |
| SEC-016 | Credential or secret leakage | 3 | 5 | 15 | 9.6 / 9.9 |
| SEC-017 | Privileged account compromise | 3 | 5 | 15 | 9.6 / 10 |

## 10. Existing Mitigations

- Scrypt password hashing
- Parameterized authentication queries
- Server-side input validation
- Authentication endpoint CSRF validation
- Default authentication requirements
- Backend role-based authorization
- Restricted demonstration account
- Session expiration
- Account deactivation enforcement
- Role-change enforcement
- Authentication cache protection
- Environment-based secret configuration
- Isolated integration test database

## 11. Remaining Security Work

- Application-wide CSRF enforcement
- Authentication and API rate limiting
- AI resource and usage limits
- Request body size limits
- Content Security Policy and security headers
- Session revocation hardening
- Password hashing cost review
- Privileged account security review
- Security event logging
- Automated dependency scanning
- Production HTTPS configuration

## 12. Security Review Policy

Threats must be reassessed following major
architecture changes, authentication changes,
new external integrations, or deployment changes.

Each mitigation must include documented verification
and regression testing.

## 13. References

- OWASP Threat Modeling Cheat Sheet:
  https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html

- OWASP Authentication Cheat Sheet:
  https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html

- OWASP Session Management Cheat Sheet:
  https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html

## 14. Disclaimer

This threat model supports educational software
development and does not constitute an independent
security certification or compliance assessment.

Public deployment remains pending completion of
the required production security controls.
