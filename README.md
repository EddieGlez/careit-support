# CareIT Support

![Tests](https://img.shields.io/badge/tests-348%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-82.77%25-brightgreen)
![Testing](https://img.shields.io/badge/testing-pytest-blue)
![Python](https://img.shields.io/badge/Python-3.13-blue)

An AI-assisted healthcare IT incident management and operational analytics portfolio project built with Python, Flask, MySQL, Pandas, and the OpenAI API.

CareIT Support demonstrates the workflow of an IT support application, from incident creation and troubleshooting to resolution tracking, SLA monitoring, reporting, and operational analysis. It uses fictional demonstration data and is intended for local development and learning.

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


## Technology Stack

### Backend

- Python
- Flask
- MySQL
- MySQL Connector/Python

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


## Testing and Quality Assurance

CareIT Support includes automated tests for application functionality, data integrity, analytical calculations, API behavior, and error handling.

### Verified Test Results

| Metric | Result |
|---|---:|
| Passing tests | 348 |
| Failed tests | 0 |
| Backend statement coverage | 82.77% |
| Minimum coverage target | 80% |
| Covered statements | 778 / 940 |
| Execution time (local run) | 13.98 seconds |

Verified on December 17, 2026, using Python 3.13.7 and pytest 9.2.0 on macOS. The badges above reflect this local test run, not a live CI status.

### Backend Coverage by Module

| Module | Statement coverage |
|---|---:|
| `ai_insights_service.py` | 85.29% |
| `ai_service.py` | 72.73% |
| `analytics.py` | 100.00% |
| `analytics_api.py` | 78.18% |
| `app.py` | 90.97% |
| `data_analysis.py` | 71.49% |
| `database.py` | 100.00% |
| `reference_service.py` | 100.00% |
| `report_service.py` | 74.63% |
| `ticket_service.py` | 85.48% |
| **Overall** | **82.77%** |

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

CRUD and newer database integration tests use the isolated test database and clean up temporary ticket records. Some older analytics tests still read the development demonstration database; full test isolation remains a planned CI improvement. Relevant AI tests use mocked responses rather than paid API calls. File export tests redirect output to temporary directories.

### Running Tests

Run the complete suite:

```bash
python -m pytest -v
```

Run the analytics regression tests only:

```bash
python -m pytest tests/test_analytics_api.py tests/test_analytics_filters.py tests/test_ai_insights.py tests/test_dashboard.py -v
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

## Development Roadmap

The incident management, AI integration, analytics dashboard, reporting, and automated testing milestones are implemented. The following work remains before public deployment:

- Authentication, secure sessions, and role-based authorization
- Security hardening and abuse prevention
- Application logging and performance optimization
- Continuous integration with GitHub Actions and standardized test isolation
- Final QA and production deployment

Statement coverage measures executed backend code, not complete behavioral correctness, frontend coverage, or security. This project is not yet production-ready.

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
