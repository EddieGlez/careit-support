# CareIT Support

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Tests](https://img.shields.io/badge/tests-701%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-85.29%25-brightgreen)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![Database](https://img.shields.io/badge/database-MySQL-orange)
![Framework](https://img.shields.io/badge/framework-Flask-lightgrey)

CareIT Support is a full-stack healthcare IT incident management and analytics platform designed to demonstrate application support, software development, data analytics and secure system administration.

The application combines Python, Flask, MySQL, Pandas and OpenAI-powered analysis to support incident tracking, ticket prioritization, SLA monitoring, operational reporting and AI-assisted troubleshooting.

Built as an independent portfolio project, CareIT Support demonstrates how modern information technology solutions can support healthcare information systems and operational decision-making.

All demonstration records are fictional. The application does not contain real patient information and is not intended for clinical use.

## Project Links

- [Portfolio — Eddie Gonzalez](https://eddiegonzalez.me)
- [Source code](https://github.com/EddieGlez/careit-support)
- Live demo: deployment pending (planned host: `careit.eddiegonzalez.me`)

**Release status:** Version 1.0 application implementation and local QA complete; hosting and release publication pending.

## Incident Management

- Create, view, update, search, filter, and delete incident tickets.
- Categorize incidents by application and department, and track priority and status.
- Record resolution notes and maintain resolution timestamps.
- Generate AI-assisted ticket classifications, suggested priorities, and troubleshooting recommendations on demand in authorized local development sessions.
- Reuse saved AI analysis for previously analyzed tickets while preserving the actual ticket priority for human decision-making.
- Validate required fields, data types, allowed values, and input lengths on the server.

## Interactive Analytics Dashboard

CareIT Support includes an interactive analytics
dashboard designed to support healthcare IT incident
management and operational performance analysis.

### Key Performance Indicators

- Total ticket volume
- Resolution rate
- SLA compliance rate
- Overdue incidents
- Current backlog
- Mean time to resolve
- Critical incident count
- AI adoption rate

### Interactive Visualizations

The analytics dashboard uses Chart.js to provide:

- Monthly ticket creation and resolution trends
- SLA distribution
- Priority distribution
- Incident volume by application
- Monthly SLA compliance trends
- Average resolution time
- Estimated historical backlog

### Advanced Analytics

- Sortable application performance tables
- Sortable department performance tables
- Searchable overdue incident queue
- Priority and status filtering
- Direct navigation to individual ticket records
- Interactive application-department incident heatmap

### Global Dashboard Filters

Analytical results can be filtered by:

- Reporting period
- Application
- Department
- Priority
- Ticket status

All dashboard calculations are performed using the
same filtered dataset to maintain consistency.

Date filters are based on ticket creation dates.
CSV report downloads currently remain unfiltered.

## AI Operational Insights

CareIT Support integrates the OpenAI API to generate
structured operational analysis based on aggregated
incident statistics.

The AI insights feature provides:

- Executive summaries
- Overall operational assessments
- Evidence-based findings
- Operational risk identification
- Prioritized recommendations
- Practical implementation steps
- Analytical limitations

The feature respects active dashboard filters and
uses Pydantic to validate structured AI responses.

AI requests are initiated only through explicit
user actions. Individual ticket descriptions,
ticket IDs and resolution notes are excluded from
the operational insights payload.

AI-generated recommendations require human review. New AI generation is disabled in production for all roles; previously saved ticket recommendations remain visible. Live AI operational insights can be explored in authorized local development sessions when enabled.

## Reporting and Data Exports

The application supports eight downloadable CSV reports:

1. Operational Summary
2. SLA Compliance
3. Application Performance
4. Department Performance
5. Monthly Trends
6. Overdue Tickets
7. Incident Matrix
8. Priority Distribution

Reports are generated using Pandas and can be
downloaded directly through the Flask application.

CSV text values are sanitized to mitigate
spreadsheet formula injection.

## Analytics API

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/analytics/summary | Operational statistics |
| GET | /api/analytics/sla | SLA performance |
| GET | /api/analytics/applications | Application metrics |
| GET | /api/analytics/departments | Department metrics |
| GET | /api/analytics/monthly | Monthly trends |
| GET | /api/analytics/overdue | Overdue incidents |
| GET | /api/analytics/priority | Priority distribution |
| GET | /api/analytics/matrix | Incident matrix |
| GET | /api/analytics/dashboard | Combined analytics |
| GET | /api/analytics/filters | Available filter options |
| POST | /api/analytics/insights | Generate AI insights |
| GET | /api/reports/{report_name}/csv | Download CSV |

All analytics and report endpoints require authentication. AI generation requires administrator or analyst permissions, an enabled AI configuration, and a non-production environment. Viewers and demo visitors can access saved ticket recommendations and read-only reports.

## Authentication and Authorization

### Authentication and Access Control

- Email and password authentication using Flask-Login.
- Scrypt password hashing with unique salts and password length validation.
- Database-backed identity, account status, and role validation.
- Administrator, Analyst, and Viewer roles with backend permission decorators.
- Role-specific frontend navigation and action controls.
- Centralized CSRF protection for POST, PUT, PATCH, and DELETE requests to matched application routes, including authentication and AI endpoints.
- Signed session cookies with HttpOnly, SameSite, and configurable Secure attributes.
- Session expiration, logout, and enforcement of account deactivation and role changes.
- Generic invalid-credentials responses and authentication response cache protection.
- Interactive command-line account creation without displaying passwords.

### Portfolio Demonstration

- One-click **Explore Live Demo** authentication without registration or visitor credentials.
- Dedicated viewer account with additional session restrictions and a persistent demonstration banner.
- Read-only dashboards, ticket search, analytics, CSV reports, and saved AI recommendations.
- Ticket creation, modification, deletion, and new AI generation are blocked.
- Configurable demo availability and session duration (up to 30 minutes).
- Reserved demo account protection prevents regular password login while the account is configured as the demo identity.
- Demo sessions are rejected when expired, disabled, or when the account is inactive or no longer a viewer.

### Role-Based Permission Matrix

| Capability | Administrator | Analyst | Viewer / Demo |
|---|:---:|:---:|:---:|
| View dashboard | Yes | Yes | Yes |
| View and search tickets | Yes | Yes | Yes |
| Create tickets | Yes | Yes | No |
| Update tickets | Yes | Yes | No |
| Resolve tickets | Yes | Yes | No |
| Delete tickets | Yes | No | No |
| View operational analytics | Yes | Yes | Yes |
| Download CSV reports | Yes | Yes | Yes |
| View saved AI recommendations | Yes | Yes | Yes |
| Generate AI recommendations (development only) | Yes* | Yes* | No |
| Generate AI operational insights (development only) | Yes* | Yes* | No |

*AI generation also requires `AI_GENERATION_ENABLED=true` in development. Production blocks new AI generation for every role.

Authorization is enforced on the server, not merely by hiding frontend controls. The demo uses the Viewer role; visitors cannot select their own role or initiate paid AI requests. Database account status and roles are evaluated on authenticated requests.

### Authentication Architecture

```mermaid
flowchart TD
    A[Visitor] --> B[Login Page]
    B --> C[Email and Password]
    B --> D[Explore Live Demo]
    C --> E[CSRF-Protected Login Endpoint]
    D --> F[CSRF-Protected Demo Endpoint]
    E --> G[Authentication Service]
    G --> H[Password Service - Scrypt]
    F --> I[Demo Service]
    G --> J[(MySQL Users Table)]
    I --> J
    H --> G
    G -->|Successful authentication| K[Flask-Login Session]
    I -->|Validated viewer| K
    K --> L[Authenticated User Loader]
    J --> L
    L --> M[Role-Based Authorization]
    M --> N[Administrator]
    M --> O[Analyst]
    M --> P[Viewer / Demo]
    N --> Q[Full Ticket Operations]
    O --> R[Operational Ticket Management]
    P --> S[Read-Only Application Access]
```

### Authentication API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/login` | Login page and optional demo entry |
| GET | `/api/auth/csrf` | Initialize CSRF token |
| POST | `/api/auth/login` | Authenticate with email and password |
| POST | `/api/auth/demo` | Establish restricted demo session |
| GET | `/api/auth/me` | Retrieve authenticated identity |
| POST | `/api/auth/logout` | End the current browser session |

Authentication is required by default for registered application routes outside the public allowlist. Unauthenticated protected API requests return HTTP 401; authenticated requests with valid CSRF tokens (where required) but insufficient permissions return HTTP 403. Missing or invalid CSRF tokens on otherwise eligible state-changing requests return HTTP 400 with `csrf_failed`.

## Technology Stack

### Backend

- Python
- Flask
- MySQL
- MySQL Connector/Python
- Flask-Login
- Flask-WTF and WTForms
- Werkzeug password hashing
- python-dotenv
- Flask-Limiter
- Redis (production rate-limit storage)
- Gunicorn (production WSGI server)

### Data Analytics

- Pandas
- SQL
- JSON
- CSV

### Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Bootstrap Icons
- Chart.js

### Artificial Intelligence

- OpenAI Responses API
- Structured Outputs
- Pydantic

### Testing and Development

- pytest
- pytest-cov
- Coverage.py
- Flask Test Client
- unittest.mock
- Git
- GitHub
- Visual Studio Code

## Local Installation and Configuration

### Prerequisites and dependencies

Use Python 3.13, a running MySQL server, and Git. From the project root:

```bash
git clone https://github.com/EddieGlez/careit-support.git
cd careit-support
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

For an existing clone, skip the clone command. Do not overwrite an existing `.env` file.

### Database initialization

Create the `careit_support` database and a dedicated application database account. Use an authorized database administrator to initialize the schema and load fictional application, department, and ticket reference/demo data using the repository's SQL scripts. Restrict the runtime account to the privileges it needs; do not run Flask using MySQL root credentials.

For a new database, initialize the application schema:

```bash
mysql -u root -p -h 127.0.0.1 careit_support < sql/schema.sql
```

For an existing database created before authentication, apply the authentication migration instead:

```bash
mysql -u root -p -h 127.0.0.1 careit_support < migrations/001_create_users_table.sql
```

Use your authorized database administrator account in place of `root` if appropriate. Review the schema and migration before applying them to an existing database.

### Environment configuration

Configure `.env` with local values; the following is a placeholder example:

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=careit_user
DB_PASSWORD=
DB_NAME=careit_support
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.4-mini
SECRET_KEY=
SESSION_COOKIE_SECURE=false
DEMO_ENABLED=false
DEMO_USER_ID=
DEMO_SESSION_MINUTES=30
APP_ENV=development
AI_GENERATION_ENABLED=false
RATE_LIMIT_STORAGE_URI=memory://
```

Generate a random Flask secret key and place the output privately in `.env`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

To enable live AI generation locally, set `AI_GENERATION_ENABLED=true` and supply an OpenAI API key and a supported model. Leave AI disabled for a no-cost demonstration. Production disables new AI generation regardless of this flag; do not provision a paid OpenAI key for the public demo. Do not publish credentials, passwords, secret keys, or real environment files. The Secure cookie setting above is for local HTTP only; production must use HTTPS and `SESSION_COOKIE_SECURE=true`.

### Create an administrator

```bash
python create_admin.py
```

Follow the interactive prompts. Passwords are entered through hidden terminal prompts and stored as Scrypt hashes.

### Create additional users

```bash
python create_user.py
```

Supported roles are `admin`, `analyst`, and `viewer` (default). Use unique email addresses and strong passwords that meet the application's password validation requirements.

### Enable portfolio demo access

Create a dedicated Viewer account using `python create_user.py`, assign a unique randomly generated password, and record its actual database user ID. Set the following in `.env`:

```dotenv
DEMO_ENABLED=true
DEMO_USER_ID=<dedicated-viewer-user-id>
DEMO_SESSION_MINUTES=30
```

Replace the placeholder ID with the numeric account ID. Restart Flask. The Explore Live Demo button will appear on the login page. Demo access is disabled by default in `.env.example`. Only enable the demo against a database containing exclusively fictional information. Keep the reserved account configuration intact and do not repurpose it as a privileged account.

### Run locally

```bash
python app.py
```

Open [http://127.0.0.1:5001/login](http://127.0.0.1:5001/login). Sign in using an account created above, or use Explore Live Demo when enabled. The Flask development server is for local use only.

## Project Structure

The following is a selected inventory of the core application and authentication-related files (not an exhaustive tree).

```text
careit-support/
├── app.py
├── database.py
├── ticket_service.py
├── reference_service.py
├── data_analysis.py
├── analytics.py
├── analytics_api.py
├── report_service.py
├── ai_service.py
├── ai_insights_service.py
├── password_service.py
├── auth_service.py
├── user_model.py
├── authorization.py
├── demo_service.py
├── create_admin.py
├── create_user.py
├── sql/
│   └── schema.sql
├── migrations/
│   └── 001_create_users_table.sql
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── tickets.html
│   ├── create_ticket.html
│   ├── ticket_details.html
│   └── analytics.html
├── static/
│   ├── css/
│   │   ├── login.css
│   │   └── auth.css
│   └── js/
│       ├── csrf.js
│       ├── create_ticket.js
│       ├── login.js
│       ├── auth.js
│       ├── ticket_details.js
│       └── analytics.js
├── tests/
│   ├── conftest.py
│   ├── test_password_service.py
│   ├── test_auth_service.py
│   ├── test_route_protection.py
│   ├── test_authorization.py
│   ├── test_rbac_integration.py
│   ├── test_demo_service.py
│   ├── test_demo_integration.py
│   ├── test_authentication_security.py
│   ├── test_csrf_security.py
│   └── test_production_security.py
├── docs/
│   └── security/
│       ├── THREAT_MODEL.md
│       └── SECURITY_REQUIREMENTS.md
├── .env.example
├── .env.test.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Testing and Quality Assurance

CareIT Support includes automated tests for application functionality, data integrity, analytical calculations, API behavior, error handling, authentication, authorization, and portfolio demo security.

### Verified Test Results

| Metric | Version 1.0 local regression |
|---|---:|
| Passing tests | 701 |
| Failed tests | 0 |
| Authentication-related tests | 330 |
| Overall measured backend statement coverage | 85.29% |
| Minimum coverage target | 80% |
| Isolated database cleanup | Passed |
| Targeted browser smoke testing | Passed |

The badges reflect reported local regression results, not live CI status. Backend statement coverage measures executed Python statements, not frontend coverage or security certification.

### Test Distribution

| Test category | Passing tests |
|---|---:|
| Original application QA suite | 348 |
| Password security | 36 |
| Authentication service | 32 |
| Route protection | 24 |
| Authorization unit tests | 36 |
| RBAC integration tests | 63 |
| Demo service unit tests | 40 |
| Demo integration tests | 49 |
| Comprehensive authentication security | 50 |
| Centralized CSRF security | 17 |
| Production security controls | 6 |
| **Total** | **701** |

### Authentication Security Coverage

- Valid and invalid credentials, malformed requests, and generic authentication errors.
- Centralized CSRF validation across all nine state-changing endpoints, including missing, invalid, cross-session and pre-login tokens.
- AI generation disabling, oversized request rejection and essential HTTP security headers.
- Session initialization, expiration, cookie attributes, and logout.
- Account deletion, deactivation, and role-change enforcement.
- Reserved demo account restrictions and demo privilege escalation prevention.
- Denied ticket mutations and database integrity following unauthorized operations.
- Blocked unauthorized AI requests and role-specific frontend controls.
- Authentication response cache protection and controlled database failure responses.

### Testing Scope

- Unit tests and MySQL-backed CRUD integration tests
- Flask application routes, REST API responses, and dashboard regression tests
- Required fields, invalid types, input limits, and malformed JSON
- SQL special-character handling, HTML escaping, and CSV formula injection mitigation
- Resolution timestamps, SLA boundaries, filtering, and analytical edge cases
- AI response schema validation, mocked OpenAI responses, caching, and failure handling
- CSV download headers, report generation, and isolated file exports
- Simulated database failures and controlled error responses

### Test Environment and Isolation

Install development dependencies from the project root with the virtual environment activated:

```bash
python -m pip install -r requirements-dev.txt
```

A running local MySQL server is required for integration tests. Configure the demonstration database using the local `.env` file. Create a separate `careit_support_test` database with the application schema and application/department reference data, and use a dedicated `careit_test_user` account with access restricted to that database.

Use `.env.test.example` as the template for `.env.test` and supply local test database credentials. Do not copy production credentials or commit either local environment file.

Database-backed CRUD, authentication, authorization, demo, and migrated analytics integration tests use the isolated test database. Temporary users and tickets are cleaned up after tests. The version 1.0 regression verified test database cleanup. Relevant AI tests mock or block external requests rather than making paid API calls. File export tests redirect output to temporary directories. Automated CI remains a future enhancement. Run tests in development mode with AI enabled for mocked AI regression cases; never target a production database.

### Running Tests

Run the complete suite:

```bash
python -m pytest -q --tb=short
```

Run the analytics regression tests only:

```bash
python -m pytest tests/test_analytics_api.py tests/test_analytics_filters.py tests/test_ai_insights.py tests/test_dashboard.py -v
```

Run authentication-related regression tests only:

```bash
python -m pytest \
  tests/test_password_service.py \
  tests/test_auth_service.py \
  tests/test_route_protection.py \
  tests/test_authorization.py \
  tests/test_rbac_integration.py \
  tests/test_demo_service.py \
  tests/test_demo_integration.py \
  tests/test_authentication_security.py -v --tb=short
```

Generate terminal, HTML, and XML coverage reports and enforce the 80% minimum:

```bash
python -m pytest \
  --cov=app \
  --cov=database \
  --cov=ticket_service \
  --cov=data_analysis \
  --cov=analytics_api \
  --cov=report_service \
  --cov=ai_service \
  --cov=ai_insights_service \
  --cov=reference_service \
  --cov=analytics \
  --cov=password_service \
  --cov=auth_service \
  --cov=user_model \
  --cov=authorization \
  --cov=demo_service \
  --cov-report=term-missing \
  --cov-report=html \
  --cov-report=xml \
  --cov-fail-under=80 \
  --cov-precision=2
```

Open the HTML report on macOS:

```bash
open htmlcov/index.html
```

Generated coverage files and local credentials should remain excluded from version control.

## Security and Production Readiness

The application follows a documented security engineering process informed by OWASP guidance and STRIDE threat modeling.

- [Threat Model](docs/security/THREAT_MODEL.md)
- [Security Requirements](docs/security/SECURITY_REQUIREMENTS.md)

These documents describe risks, trust boundaries, mitigations and acceptance criteria. They are planning documents and may include controls deferred beyond version 1.0.

### Implemented Security Controls

- Scrypt password hashing, parameterized SQL queries, and server-side input validation.
- Authentication by default for protected routes, database-backed account status and role checks, and server-side RBAC.
- Centralized Flask-WTF CSRF enforcement with a shared same-origin frontend request utility and session-bound tokens.
- Signed session cookies, session expiration, HttpOnly and SameSite attributes, and mandatory Secure cookies in production.
- Restricted demo sessions, reserved demo account protection, generic authentication errors and no-store response caching.
- Production-only IP-based rate limiting through Flask-Limiter and Redis-backed storage.
- A 64 KiB request body limit and standardized JSON security errors (400, 413 and 429).
- HTTP security headers: X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy and production HSTS.
- Production trusted-host configuration and disabled Flask development server startup in production.
- Backend enforcement that disables new AI generation in production, including for administrators and analysts; corresponding generation controls are hidden.
- Environment-based credential management, isolated integration testing and Gunicorn support.

### Production Rate Limits

| Scope | Configured limit per client IP |
|---|---|
| Application-wide requests | 300 per minute |
| Standard login | 5 per minute and 20 per hour |
| Demo login | 10 per minute |
| CSRF token retrieval | 60 per minute |

These limits are configured for production; Redis connectivity, actual enforcement and trustworthy client IP handling must be verified on the hosting platform.

### Deployment Configuration

The planned production host is `careit.eddiegonzalez.me`. Use a production WSGI server, a restricted MySQL account and a Redis service. Supply configuration privately through the hosting environment, not through committed credentials.

```dotenv
APP_ENV=production
AI_GENERATION_ENABLED=false
SESSION_COOKIE_SECURE=true
RATE_LIMIT_STORAGE_URI=<private-redis-connection-uri>
DEMO_ENABLED=true
DEMO_USER_ID=<dedicated-viewer-user-id>
DEMO_SESSION_MINUTES=30
```

Also configure the database connection and a unique production `SECRET_KEY`. Do not copy local test credentials or include a paid OpenAI API key. The demo must use fictional records only. The placeholders above must be replaced with actual deployment values.

Gunicorn application entry point:

```bash
gunicorn app:app
```

The hosting platform determines the bind address, port, worker configuration and trusted proxy settings. HTTPS termination, HTTP-to-HTTPS redirects and debug disabling must be confirmed in the deployed environment. HSTS does not itself configure HTTPS or redirect incoming HTTP requests.

### Release and Deployment Status

Local implementation and regression testing for version 1.0 are complete. Before public launch, complete the dependency vulnerability audit, configure hosting and HTTPS, verify Redis-backed rate limits and proxy handling, confirm production database isolation and fictional-only data, and perform a focused live smoke test. The live demo URL will be added after deployment is verified.

### Known Limitations and Future Enhancements

- New AI generation is intentionally unavailable in production; saved ticket recommendations remain accessible.
- CSV reports are not scoped to the active dashboard filters.
- A comprehensive Content Security Policy, structured security logging, performance optimization and automated CI/CD are deferred.
- Clearing a signed client-side session cookie does not independently revoke a previously copied cookie; server-side session revocation is a future enhancement.
- IP-based rate limits are not comprehensive protection against distributed abuse. Independent penetration testing and password hashing cost review are outside the initial portfolio scope.

Local automated tests establish behavior in tested scenarios, not independent security certification or full production verification.

## Version 1.0 Roadmap

- [x] Full-stack incident management and MySQL data architecture
- [x] AI-assisted ticket analysis and operational insights
- [x] Interactive analytics, SLA monitoring and CSV reporting
- [x] Authentication, RBAC and restricted portfolio demonstration
- [x] Centralized CSRF protection and essential production security implementation
- [x] Local QA: 701 passing tests, zero failures, 85.29% backend coverage
- [ ] Final dependency vulnerability review and GitHub v1.0.0 release
- [ ] Production hosting, custom domain, HTTPS and live environment verification
- [ ] Portfolio publication

## Project Disclaimer

CareIT Support is an independent educational portfolio project. All incident records are intended to be fictional. SLA targets are demonstration values and do not represent official healthcare organization policies.

The project is not affiliated with or endorsed by any healthcare organization. It is not a certified clinical information system and must not be used to store protected health information (PHI), real patient records or other sensitive healthcare data.
