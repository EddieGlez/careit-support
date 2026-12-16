

import json

from data_analysis import (
    load_ticket_data,
    prepare_ticket_data,
    filter_ticket_data,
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




def get_prepared_dataset(filters=None):

    # Retrieve records from MySQL
    df = load_ticket_data()

    # Clean and transform the records
    df = prepare_ticket_data(df)

    # Apply optional dashboard filters
    if filters:

        df = filter_ticket_data(
            df,
            **filters
        )

    # Calculate SLA information
    df = calculate_sla_compliance(df)

    return df


def get_filter_options():

    df = prepare_ticket_data(
        load_ticket_data()
    )

    applications = sorted(
        df["application"].dropna().unique().tolist()
    )

    departments = sorted(
        df["department"].dropna().unique().tolist()
    )

    return {

        "applications": applications,

        "departments": departments,

        "priorities": [
            "Critical",
            "High",
            "Medium",
            "Low"
        ],

        "statuses": [
            "Open",
            "In Progress",
            "Resolved",
            "Closed"
        ]

    }


def dataframe_to_records(df):

    return json.loads(
        df.to_json(
            orient="records",
            date_format="iso",
            force_ascii=False
        )
    )


def get_operational_summary(df):

    return calculate_performance_metrics(df)


def get_sla_summary(df):

    return calculate_sla_metrics(df)


def get_application_analytics(df):

    performance = analyze_application_performance(df)

    return dataframe_to_records(performance)


def get_department_analytics(df):

    performance = analyze_department_performance(df)

    return dataframe_to_records(performance)


def get_monthly_analytics(df):

    monthly = analyze_monthly_trends(df)

    return dataframe_to_records(monthly)


def get_overdue_analytics(df):

    overdue = get_overdue_tickets(df)

    return dataframe_to_records(overdue)


def get_priority_analytics(df):

    distribution = analyze_priority_distribution(df)

    return dataframe_to_records(distribution)


def get_matrix_analytics(df):

    matrix = analyze_application_department_matrix(df)

    matrix = matrix.reset_index()

    return dataframe_to_records(matrix)



def get_dashboard_analytics(df):

    return {

        "summary":
            get_operational_summary(df),

        "sla":
            get_sla_summary(df),

        "applications":
            get_application_analytics(df),

        "departments":
            get_department_analytics(df),

        "monthly":
            get_monthly_analytics(df),

        "overdue":
            get_overdue_analytics(df),

        "priority":
            get_priority_analytics(df),

        "matrix":
            get_matrix_analytics(df)

    }


ANALYTICS_HANDLERS = {

    "summary":
        get_operational_summary,

    "sla":
        get_sla_summary,

    "applications":
        get_application_analytics,

    "departments":
        get_department_analytics,

    "monthly":
        get_monthly_analytics,

    "overdue":
        get_overdue_analytics,

    "priority":
        get_priority_analytics,

    "matrix":
        get_matrix_analytics,

    "dashboard":
        get_dashboard_analytics

}


if __name__ == "__main__":

    df = get_prepared_dataset()

    result = get_dashboard_analytics(df)

    print("\nANALYTICS API SERVICE TEST")
    print("=" * 50)

    print(
        json.dumps(
            result["summary"],
            indent=4,
            allow_nan=False
        )
    )

    print("\nAVAILABLE ANALYTICS DATASETS")
    print("=" * 50)

    for name in result:

        print(f"Available: {name}")

    print("\nValidating JSON serialization...")

    json.dumps(result, allow_nan=False)

    print("JSON validation successful!")
