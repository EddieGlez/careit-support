# CareIT Support

![Tests](https://img.shields.io/badge/tests-678%20passing-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-85.65%25-brightgreen)
![Authentication](https://img.shields.io/badge/authentication-Flask--Login-blue)
![Authorization](https://img.shields.io/badge/authorization-RBAC-blue)
![Password Security](https://img.shields.io/badge/passwords-scrypt-green)
![Demo](https://img.shields.io/badge/portfolio-read--only%20demo-blue)

CareIT Support is a full-stack healthcare IT operations and incident management portfolio platform that simulates enterprise healthcare information systems support.

The application combines ticket lifecycle management, service-level agreement (SLA) monitoring, operational analytics, AI-assisted incident classification, automated reporting, and role-based access control.

Built with Python, Flask, MySQL, Pandas, JavaScript, Bootstrap, Chart.js, and the OpenAI API, CareIT Support demonstrates healthcare IT workflows, software engineering, database management, application security, and automated quality assurance.

The platform includes administrator and analyst workflows, read-only viewer permissions, and credential-free portfolio demonstration access. Demonstration data is intended to be exclusively fictional. The application remains in local development pending production security hardening.

## Incident Management

- Create, view, update, search, filter, and delete incident tickets.
- Categorize incidents by application and department, and track priority and status.
- Record resolution notes and maintain resolution timestamps.
- Generate AI-assisted ticket classifications, suggested priorities, and troubleshooting recommendations on demand.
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

AI-generated recommendations require human review.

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

All analytics and report endpoints require authentication. AI generation requires administrator or analyst permissions; viewers and demo visitors can access existing results and read-only reports.

## Authentication and Authorization

### Authentication and Access Control

- Email and password authentication using Flask-Login.
- Scrypt password hashing with unique salts and password length validation.
- Database-backed identity, account status, and role validation.
- Administrator, Analyst, and Viewer roles with backend permission decorators.
- Role-specific frontend navigation and action controls.
- CSRF protection for login, logout, and demo authentication endpoints.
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
| Generate AI recommendations | Yes | Yes | No |
| Generate AI operational insights | Yes | Yes | No |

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

Authentication is required by default for registered application routes outside the public allowlist. Unauthenticated protected API requests return HTTP 401; authenticated requests lacking permissions return HTTP 403.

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
cp .env.example .env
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
```

Generate a random Flask secret key and place the output privately in `.env`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Supply an OpenAI API key for live AI generation. Do not publish credentials, passwords, secret keys, or real environment files. The Secure cookie setting above is for local HTTP only; production must use HTTPS and `SESSION_COOKIE_SECURE=true`.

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
│   ├── ticket_details.html
│   └── analytics.html
├── static/
│   ├── css/
│   │   ├── login.css
│   │   └── auth.css
│   └── js/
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
│   └── test_authentication_security.py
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

| Metric | Latest local milestone |
|---|---:|
| Passing tests | 678 |
| Failed tests | 0 |
| Authentication-related tests | 330 |
| Overall measured backend statement coverage | 85.65% |
| Minimum coverage target | 80% |

The badges reflect the reported local authentication milestone, not live CI status. The original December 17, 2026 QA baseline was 348 passing tests and 82.77% backend coverage (778 of 940 statements, 13.98 seconds). The latest suite measures additional authentication modules, so coverage figures are not directly comparable over an identical codebase. Current per-module percentages and execution time are available from the generated coverage report.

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
| **Total** | **678** |

### Authentication Security Coverage

- Valid and invalid credentials, malformed requests, and generic authentication errors.
- Authentication endpoint CSRF validation, including foreign and pre-login tokens.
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

Database-backed CRUD, authentication, authorization, demo, and migrated analytics integration tests use the isolated test database. Temporary users and tickets are cleaned up after tests. The final authentication regression verified test database cleanup. Relevant AI tests mock or block external requests rather than making paid API calls. File export tests redirect output to temporary directories. Standardized test isolation and reproducible CI setup remain part of the planned CI phase.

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


### Security Engineering Documentation

The application follows a documented security
hardening process informed by OWASP guidance
and STRIDE threat modeling.

- [Threat Model](docs/security/THREAT_MODEL.md)
- [Security Requirements](docs/security/SECURITY_REQUIREMENTS.md)

These documents describe identified security risks,
application trust boundaries, proposed mitigations,
and measurable acceptance criteria for production
readiness.


### Implemented Security Controls

- Scrypt password hashing and parameterized authentication database queries.
- Authentication endpoint CSRF protection and default authentication for protected registered routes.
- Server-side RBAC and role-specific interface controls.
- Database-backed identity, role, and account status validation.
- Signed session cookies, session expiration, HttpOnly and SameSite attributes, and configurable Secure attributes.
- Restricted demo sessions and reserved demo account protection.
- Generic authentication errors and no-store response cache protection.
- Environment-based credential management and isolated integration test database.

### Remaining Production Security Work

- Application-wide CSRF enforcement for state-changing operations.
- Authentication, demo, API, and AI rate limiting and abuse prevention.
- Request body size and resource limits.
- Security headers and Content Security Policy (CSP).
- Session replay and server-side revocation hardening; clearing a signed client-side session cookie does not independently revoke a previously copied cookie.
- Password hashing cost review and timing-based account enumeration assessment.
- Structured application and security event logging.
- Automated dependency vulnerability scanning and CI enforcement.
- Production HTTPS, Secure cookies, disabled debug mode, and production-grade WSGI serving.
- Restricted production database access, fictional-only data verification, and operational monitoring.

CareIT Support is not yet ready for unrestricted public production deployment. Automated test results establish behavior in tested scenarios, not independent security certification. Statement coverage measures executed backend code, not complete behavioral correctness, frontend coverage, or security. The application is not a certified clinical information system and must not be used to store protected health information (PHI) or real patient records.

## Development Roadmap

- [x] Database architecture and seed data
- [x] Flask application architecture
- [x] Ticket lifecycle management
- [x] Application and department reference data
- [x] AI-assisted ticket analysis
- [x] SLA monitoring and operational analytics
- [x] CSV reporting
- [x] Interactive analytics dashboard
- [x] Comprehensive application quality assurance
- [x] User authentication and password security
- [x] Role-based access control
- [x] Restricted portfolio demonstration access
- [x] Authentication security integration testing and final review
- [ ] Application-wide security and abuse prevention (9.6)
- [ ] Structured application and security logging (9.7)
- [ ] Performance optimization (9.8)
- [ ] Continuous integration and deployment with GitHub Actions (9.9)
- [ ] Final production quality assurance (9.10)
- [ ] Secure production deployment (10)

## Project Disclaimer

CareIT Support is an independent educational
portfolio project.

All incident records are intended to be fictional.
SLA targets are demonstration values and do not
represent official healthcare organization policies.

The project is not affiliated with or endorsed by
any healthcare organization.

The application is currently a local development
demonstration and is not intended for production
healthcare use.
