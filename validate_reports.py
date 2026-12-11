
import pandas as pd

from report_service import EXPORT_DIR


def validate_exports():

    # Locate existing export folders
    folders = sorted(
        folder
        for folder in EXPORT_DIR.iterdir()
        if folder.is_dir()
    )

    if not folders:

        raise RuntimeError(
            "No exported reports found"
        )

    latest_folder = folders[-1]

    expected_reports = [
        "operational_summary",
        "sla_summary",
        "application_performance",
        "department_performance",
        "monthly_trends",
        "overdue_tickets",
        "incident_matrix",
        "priority_distribution"
    ]

    reports = {}

    for report_name in expected_reports:

        file_path = (
            latest_folder / f"{report_name}.csv"
        )

        reports[report_name] = pd.read_csv(
            file_path
        )

    # Retrieve the operational metrics
    metrics = reports[
        "operational_summary"
    ].set_index("metric")["value"]

    # Retrieve SLA metrics
    sla = reports[
        "sla_summary"
    ].set_index("metric")["value"]

    total_tickets = int(metrics["total_tickets"])

    completed_tickets = int(
        metrics["completed_tickets"]
    )

    overdue_tickets = int(sla["overdue_tickets"])

    matrix = reports["incident_matrix"]

    matrix_total = matrix.loc[
        matrix["department"] == "Total",
        "Total"
    ].iloc[0]

    checks = {

        "Application totals match":
            reports["application_performance"][
                "total_tickets"
            ].sum() == total_tickets,

        "Department totals match":
            reports["department_performance"][
                "total_tickets"
            ].sum() == total_tickets,

        "Monthly created totals match":
            reports["monthly_trends"][
                "tickets_created"
            ].sum() == total_tickets,

        "Monthly resolved totals match":
            reports["monthly_trends"][
                "tickets_resolved"
            ].sum() == completed_tickets,

        "Overdue totals match":
            len(reports["overdue_tickets"])
            == overdue_tickets,

        "Priority totals match":
            reports["priority_distribution"][
                "total_tickets"
            ].sum() == total_tickets,

        "Incident matrix total matches":
            matrix_total == total_tickets,

        "SLA met totals match":
            reports["monthly_trends"][
                "sla_met"
            ].sum() == int(sla["sla_met"]),

        "SLA breached totals match":
            reports["monthly_trends"][
                "sla_breached"
            ].sum() == int(sla["sla_breached"])

    }

    print("\nCSV REPORT VALIDATION")
    print("=" * 50)

    print(f"Reports loaded: {len(reports)}")

    for label, result in checks.items():

        print(f"{label}: {bool(result)}")

    if all(checks.values()):

        print("\nAll validation checks passed!")

    else:

        print("\nSome validation checks failed.")

    return all(checks.values())


if __name__ == "__main__":

    if not validate_exports():

        raise SystemExit(1)
