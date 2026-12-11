
import pandas as pd

from pathlib import Path
from datetime import datetime
from io import StringIO

from data_analysis import (
    load_ticket_data,
    prepare_ticket_data,
    calculate_performance_metrics,
    calculate_sla_compliance,
    calculate_sla_metrics,
    get_overdue_tickets,
    analyze_application_performance,
    analyze_department_performance,
    analyze_application_department_matrix,
    analyze_priority_distribution,
    analyze_monthly_trends
)

BASE_DIR = Path(__file__).resolve().parent

EXPORT_DIR = BASE_DIR / "exports"


def generate_reports():

    # Load and prepare the dataset once
    df = load_ticket_data()

    df = prepare_ticket_data(df)

    df = calculate_sla_compliance(df)

    # Calculate operational metrics
    operational_metrics = (
        calculate_performance_metrics(df)
    )

    # Calculate SLA metrics
    sla_metrics = calculate_sla_metrics(df)

    # Convert dictionaries into DataFrames
    operational_summary = pd.DataFrame(
        list(operational_metrics.items()),
        columns=["metric", "value"]
    )

    sla_summary = pd.DataFrame(
        list(sla_metrics.items()),
        columns=["metric", "value"]
    )

    # Generate all analytical reports
    reports = {

        "operational_summary":
            operational_summary,

        "sla_summary":
            sla_summary,

        "application_performance":
            analyze_application_performance(df),

        "department_performance":
            analyze_department_performance(df),

        "monthly_trends":
            analyze_monthly_trends(df),

        "overdue_tickets":
            get_overdue_tickets(df),

        "incident_matrix":
            analyze_application_department_matrix(
                df
            ).reset_index(),

        "priority_distribution":
            analyze_priority_distribution(df)

    }

    return reports



def sanitize_csv_data(df):

    df = df.copy()

    def sanitize_value(value):

        if isinstance(value, str):

            if (
                value.startswith(("\t", "\r", "\n"))
                or value.lstrip().startswith(
                    ("=", "+", "-", "@")
                )
            ):

                return "'" + value

        return value

    # Sanitize column headings
    df.columns = [
        sanitize_value(column)
        for column in df.columns
    ]

    # Sanitize text values
    for column in df.columns:

        df[column] = df[column].map(
            sanitize_value
        )

    return df


def export_all_reports():

    # Generate the analytical reports
    reports = generate_reports()

    # Create a timestamped export folder
    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S-%f"
    )

    export_folder = EXPORT_DIR / timestamp

    export_folder.mkdir(
        parents=True,
        exist_ok=False
    )

    exported_files = []

    # Export each report
    for report_name, dataframe in reports.items():

        file_path = (
            export_folder / f"{report_name}.csv"
        )

        safe_dataframe = sanitize_csv_data(
            dataframe
        )

        safe_dataframe.to_csv(

            file_path,

            index=False,

            encoding="utf-8-sig",

            na_rep=""

        )

        exported_files.append(file_path)

    return exported_files


def generate_report_csv(report_name):

    reports = generate_reports()

    if report_name not in reports:

        raise ValueError("Invalid report name")

    dataframe = sanitize_csv_data(
        reports[report_name]
    )

    buffer = StringIO()

    dataframe.to_csv(

        buffer,

        index=False,

        na_rep=""

    )

    csv_content = buffer.getvalue()

    buffer.close()

    # Add UTF-8 BOM for Excel compatibility
    return "\ufeff" + csv_content


if __name__ == "__main__":

    print("\nCAREIT SUPPORT")

    print("CSV REPORT GENERATION")

    print("=" * 50)

    try:

        exported_files = export_all_reports()

        for file_path in exported_files:

            file_size = file_path.stat().st_size

            print(
                f"Exported: {file_path.name}"
                f" ({file_size:,} bytes)"
            )

        print("\nEXPORT SUMMARY")

        print("=" * 50)

        print(
            f"Total reports: {len(exported_files)}"
        )

        print(
            f"Export directory: "
            f"{exported_files[0].parent}"
        )

        print("\nAll reports exported successfully!")

    except Exception as error:

        print(
            f"\nReport generation failed: {error}"
        )

        raise SystemExit(1)
