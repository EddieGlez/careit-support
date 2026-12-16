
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

- Pytest
- unittest.mock
- Git
- GitHub
- Visual Studio Code


## Testing

The analytics test suite covers API responses,
report downloads, dashboard filtering,
data consistency, error handling and mocked
AI operational insight generation.

Run the analytics test suite:

```bash
python -m pytest tests/test_analytics_api.py tests/test_analytics_filters.py tests/test_ai_insights.py tests/test_dashboard.py -v
```

A running local MySQL database with the demonstration
schema and seed data is required.

AI services are mocked during these automated tests,
preventing unnecessary external API requests.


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
