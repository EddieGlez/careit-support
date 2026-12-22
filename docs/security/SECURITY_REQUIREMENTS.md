
# CareIT Support — Security Requirements

## 1. Purpose

Define measurable application security requirements
and acceptance criteria before public deployment.

## 2. Application-Wide CSRF Protection

Requirement ID: SR-001

Implementation stage: 9.6.2

- Require valid CSRF tokens for state-changing requests.
- Preserve authentication and authorization checks.
- Integrate CSRF handling into frontend requests.
- Reject missing, invalid, or expired tokens.
- Update automated test fixtures.

Acceptance criteria:

- Valid authorized requests continue to work.
- Requests missing required CSRF tokens are rejected.
- Invalid and foreign-session tokens are rejected.
- Read-only GET requests remain available.
- No regressions in existing application workflows.

## 3. Authentication Rate Limiting

Requirement ID: SR-002

Implementation stage: 9.6.3

Proposed initial limits:

- Failed login attempts: 5 per 15 minutes per identifier.
- Additional IP-based authentication limits.
- Demo authentication: 10 requests per minute per IP.

Acceptance criteria:

- Excessive requests receive HTTP 429.
- Rate limits expire correctly.
- Error messages do not disclose account existence.
- Proxy and client IP handling are appropriately trusted.
- Production limits work across application workers.

## 4. API and AI Abuse Prevention

Requirement ID: SR-003

Implementation stage: 9.6.4

Proposed initial limits:

- API reads: 120 per minute.
- Ticket mutations: 30 per minute per user.
- AI ticket analysis: 10 per hour per user.
- AI operational insights: 5 per hour per user.
- Shared AI ceiling: 100 requests per day.

Acceptance criteria:

- Unauthorized roles cannot invoke AI services.
- Excessive requests are rejected before AI invocation.
- Rejected requests do not consume paid AI requests.
- Concurrency is controlled.
- AI-generated output remains untrusted.
- Usage and billing safeguards are reviewed.

## 5. Request and Resource Limits

Requirement ID: SR-004

Implementation stage: 9.6.5

- Proposed request body limit: 64 KiB.
- Preserve existing field-length validation.
- Preserve appropriate external service timeouts.
- Limit excessive resource consumption.

Acceptance criteria:

- Oversized requests receive HTTP 413.
- Valid requests within limits remain functional.
- Rejected requests do not modify database records.

## 6. HTTP Security Headers

Requirement ID: SR-005

Implementation stage: 9.6.6

Required policies:

- Content-Security-Policy
- X-Content-Type-Options
- X-Frame-Options
- Referrer-Policy
- Permissions-Policy
- Strict-Transport-Security in production
- Appropriate Cache-Control

Acceptance criteria:

- Required headers are returned.
- Existing charts, styling, and interactions work.
- Unauthorized framing is restricted.
- External resource origins are explicitly reviewed.
- Production HTTPS policies are verified after deployment.

## 7. Session Security

Requirement ID: SR-006

Implementation stage: 9.6.7

- Maintain session expiration.
- Evaluate server-side session revocation.
- Enforce account deactivation and role changes.
- Protect against reuse of revoked sessions.
- Preserve restricted demo session behavior.
- Review additional privileged-account protections.

Acceptance criteria:

- Expired and revoked sessions are rejected.
- Logout invalidates the intended server-side session.
- Demo sessions cannot gain elevated permissions.
- Production cookies require secure transmission.

## 8. Password Security Review

Requirement ID: SR-007

Implementation stage: 9.6.8

- Review Scrypt cost configuration.
- Measure password verification performance.
- Evaluate compatibility with existing stored hashes.
- Preserve password length validation.
- Avoid plaintext passwords in logs and responses.

Acceptance criteria:

- Approved password hashing parameters are documented.
- Existing authorized users remain functional.
- Invalid credentials are rejected.
- Authentication resource costs remain manageable.

## 9. Security Event Logging

Requirement ID: SR-008

Implementation stage: 9.7

Record appropriate events for:

- Authentication failures and successes
- Permission denials
- Rate limit violations
- Session invalidation
- AI usage and service failures
- Unexpected application errors

Never log passwords, session cookies, CSRF tokens,
API keys, or other authentication secrets.

## 10. Automated Security Testing

Requirement ID: SR-009

Implementation stage: 9.6.9

- Add tests for new security controls.
- Preserve existing 678-test regression baseline.
- Maintain minimum overall backend coverage of 80%.
- Use the isolated MySQL test database.
- Mock or block external AI requests.

## 11. Production Release Requirements

Requirement ID: SR-010

Implementation stages: 9.9 and 10

- HTTPS enabled.
- Secure session cookies enabled.
- Flask debug mode disabled.
- Database credentials restricted.
- Secrets excluded from source control.
- Dependency vulnerabilities reviewed.
- Fictional-only demonstration dataset verified.
- Security monitoring configured.
- Critical security findings resolved.

## 12. Change Management

Security thresholds and limits are initial proposals.

Changes must be supported by testing, documented
rationale, and review of operational consequences.

## 13. Current Status

Security hardening is in progress.

The application is not yet approved for unrestricted
public production deployment.
