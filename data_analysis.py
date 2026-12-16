import pandas as pd

from database import connect_database

SLA_TARGETS = {
    "Critical": 4,
    "High": 24,
    "Medium": 48,
    "Low": 72
}


def load_ticket_data():

    connection = None
    cursor = None

    try:

        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                t.ticket_id,
                t.title,
                a.name AS application,
                d.name AS department,
                t.priority,
                t.status,
                t.created_at,
                t.updated_at,
                t.resolved_at,
                t.ai_category,
                t.ai_suggested_priority
            FROM tickets t
            INNER JOIN applications a
                ON t.application_id = a.application_id
            INNER JOIN departments d
                ON t.department_id = d.department_id
        """

        cursor.execute(query)

        records = cursor.fetchall() #Retrieves SQL results

        columns = [
            column[0]
            for column in cursor.description
        ]

        dataframe = pd.DataFrame(
            records,
            columns=columns
        )

        return dataframe

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def prepare_ticket_data(df):

    # Work with a copy of the original dataset
    df = df.copy()

    # Convert timestamp columns to datetime
    date_columns = [
        "created_at",
        "updated_at",
        "resolved_at"
    ]

    for column in date_columns:

        df[column] = pd.to_datetime(
            df[column],
            errors="coerce"
        )

    # Remove unnecessary whitespace
    text_columns = [
        "application",
        "department",
        "priority",
        "status"
    ]

    for column in text_columns:

        df[column] = df[column].str.strip()

    # Identify completed tickets
    df["is_completed"] = df["status"].isin(
        ["Resolved", "Closed"]
    )

    # Calculate resolution time in hours
    df["resolution_hours"] = (
        df["resolved_at"] - df["created_at"]
    ).dt.total_seconds() / 3600

    # Exclude invalid or unresolved durations
    valid_resolution = (
        df["is_completed"]
        & df["resolution_hours"].ge(0)
    )

    df["resolution_hours"] = df[
        "resolution_hours"
    ].where(valid_resolution)

    # Extract creation month
    df["created_month"] = (
        df["created_at"].dt.to_period("M")
    )

    # Extract resolution month
    df["resolved_month"] = (
        df["resolved_at"].dt.to_period("M")
    )

    # Identify tickets analyzed by AI
    df["ai_analyzed"] = (
        df["ai_category"].notna()
        & df["ai_suggested_priority"].notna()
    )

    return df


def filter_ticket_data(
    df,
    date_range="all",
    application=None,
    department=None,
    priority=None,
    status=None
):

    df = df.copy()

    # Define the current reporting time
    now = pd.Timestamp.now()

    # Filter by reporting period
    if date_range in ["30", "90", "180"]:

        start_date = now - pd.Timedelta(
            days=int(date_range)
        )

        df = df[
            df["created_at"].ge(start_date)
            & df["created_at"].le(now)
        ]

    elif date_range == "year":

        start_date = pd.Timestamp(
            year=now.year,
            month=1,
            day=1
        )

        df = df[
            df["created_at"].ge(start_date)
            & df["created_at"].le(now)
        ]

    elif date_range != "all":

        raise ValueError("Invalid date range")


    # Filter by application
    if application:

        df = df[
            df["application"] == application
        ]


    # Filter by department
    if department:

        df = df[
            df["department"] == department
        ]


    # Filter by priority
    if priority:

        df = df[
            df["priority"] == priority
        ]


    # Filter by status
    if status:

        df = df[
            df["status"] == status
        ]


    return df.reset_index(drop=True)


def calculate_performance_metrics(df):

    total_tickets = len(df)

    open_tickets = int(
        (df["status"] == "Open").sum()
    )

    in_progress_tickets = int(
        (df["status"] == "In Progress").sum()
    )

    completed_tickets = int(
        df["is_completed"].sum()
    )

    critical_tickets = int(
        (df["priority"] == "Critical").sum()
    )

    ai_analyzed_tickets = int(
        df["ai_analyzed"].sum()
    )

    if total_tickets > 0:

        resolution_rate = (
            completed_tickets / total_tickets
        ) * 100

        ai_adoption_rate = (
            ai_analyzed_tickets / total_tickets
        ) * 100

    else:

        resolution_rate = 0
        ai_adoption_rate = 0

    valid_resolution_times = (
        df["resolution_hours"].dropna()
    )

    if not valid_resolution_times.empty:

        average_resolution_hours = round(
            float(valid_resolution_times.mean()),
            2
        )

    else:

        average_resolution_hours = None

    return {
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress_tickets": in_progress_tickets,
        "completed_tickets": completed_tickets,
        "critical_tickets": critical_tickets,
        "resolution_rate": round(resolution_rate, 2),
        "average_resolution_hours":
            average_resolution_hours,
        "ai_analyzed_tickets": ai_analyzed_tickets,
        "ai_adoption_rate": round(ai_adoption_rate, 2)
    }



def calculate_sla_compliance(df):

    df = df.copy()

    now = pd.Timestamp.now()

    # Assign an SLA target based on priority
    df["sla_target_hours"] = (
        df["priority"].map(SLA_TARGETS)
    )

    # Calculate elapsed time for unresolved tickets
    df["ticket_age_hours"] = (
        now - df["created_at"]
    ).dt.total_seconds() / 3600

    # Completed tickets use resolution time.
    # Unresolved tickets use current ticket age.
    df["sla_elapsed_hours"] = (
        df["resolution_hours"].where(
            df["is_completed"],
            df["ticket_age_hours"]
        )
    )

    # Calculate remaining time
    df["sla_remaining_hours"] = (
        df["sla_target_hours"]
        - df["sla_elapsed_hours"]
    )

    # Identify valid records
    valid = (
        df["sla_target_hours"].notna()
        & df["sla_elapsed_hours"].notna()
        & df["sla_elapsed_hours"].ge(0)
        & df["created_at"].le(now)
        & df["status"].isin([
            "Open",
            "In Progress",
            "Resolved",
            "Closed"
        ])
        & (
            ~df["is_completed"]
            | df["resolved_at"].le(now)
        )
    )

    # Default classification
    df["sla_status"] = "Unknown"

    # Completed within SLA
    df.loc[
        valid
        & df["is_completed"]
        & (df["sla_remaining_hours"] >= 0),
        "sla_status"
    ] = "Met"

    # Completed outside SLA
    df.loc[
        valid
        & df["is_completed"]
        & (df["sla_remaining_hours"] < 0),
        "sla_status"
    ] = "Breached"

    # Unresolved and within SLA
    df.loc[
        valid
        & ~df["is_completed"]
        & (df["sla_remaining_hours"] >= 0),
        "sla_status"
    ] = "Within SLA"

    # Unresolved and overdue
    df.loc[
        valid
        & ~df["is_completed"]
        & (df["sla_remaining_hours"] < 0),
        "sla_status"
    ] = "Overdue"

    return df


def calculate_sla_metrics(df):

    met = int(
        (df["sla_status"] == "Met").sum()
    )

    breached = int(
        (df["sla_status"] == "Breached").sum()
    )

    within_sla = int(
        (df["sla_status"] == "Within SLA").sum()
    )

    overdue = int(
        (df["sla_status"] == "Overdue").sum()
    )

    unknown = int(
        (df["sla_status"] == "Unknown").sum()
    )

    evaluated_tickets = met + breached

    if evaluated_tickets > 0:

        compliance_rate = round(
            (met / evaluated_tickets) * 100,
            2
        )

    else:

        compliance_rate = None

    return {
        "sla_met": met,
        "sla_breached": breached,
        "within_sla": within_sla,
        "overdue_tickets": overdue,
        "unknown_sla": unknown,
        "evaluated_tickets": evaluated_tickets,
        "sla_compliance_rate": compliance_rate
    }


def get_overdue_tickets(df):

    overdue = df[
        df["sla_status"] == "Overdue"
    ].copy()

    # Convert negative remaining time
    # into positive overdue hours
    overdue["hours_overdue"] = (
        -overdue["sla_remaining_hours"]
    ).round(2)

    # Assign a numeric priority ranking
    priority_order = {
        "Critical": 1,
        "High": 2,
        "Medium": 3,
        "Low": 4
    }

    overdue["priority_rank"] = (
        overdue["priority"].map(priority_order)
    )

    # Sort urgent incidents first
    overdue = overdue.sort_values(
        by=[
            "priority_rank",
            "hours_overdue"
        ],
        ascending=[True, False]
    )

    return overdue[[
        "ticket_id",
        "title",
        "application",
        "department",
        "priority",
        "status",
        "sla_target_hours",
        "hours_overdue"
    ]]


def analyze_group_performance(df, group_column):

    # Validate the requested grouping
    if group_column not in ["application", "department"]:
        raise ValueError("Invalid grouping column")

    df = df.copy()

    # Create calculated indicators
    df["is_unresolved"] = df["status"].isin(
        ["Open", "In Progress"]
    )

    df["is_critical"] = (
        df["priority"] == "Critical"
    )

    df["sla_met_flag"] = (
        df["sla_status"] == "Met"
    )

    df["sla_breached_flag"] = (
        df["sla_status"] == "Breached"
    )

    df["is_overdue"] = (
        df["sla_status"] == "Overdue"
    )

    # Group records and calculate statistics
    performance = df.groupby(
        group_column
    ).agg(

        total_tickets=(
            "ticket_id", "count"
        ),

        completed_tickets=(
            "is_completed", "sum"
        ),

        unresolved_tickets=(
            "is_unresolved", "sum"
        ),

        critical_tickets=(
            "is_critical", "sum"
        ),

        average_resolution_hours=(
            "resolution_hours", "mean"
        ),

        sla_met=(
            "sla_met_flag", "sum"
        ),

        sla_breached=(
            "sla_breached_flag", "sum"
        ),

        overdue_tickets=(
            "is_overdue", "sum"
        ),

        ai_analyzed_tickets=(
            "ai_analyzed", "sum"
        )

    ).reset_index()

    # Calculate resolution rate
    performance["resolution_rate"] = (

        performance["completed_tickets"]
        / performance["total_tickets"]

    ) * 100

    # Calculate tickets eligible for SLA evaluation
    performance["evaluated_tickets"] = (

        performance["sla_met"]
        + performance["sla_breached"]

    )

    # Avoid division by zero
    denominator = performance[
        "evaluated_tickets"
    ].where(
        performance["evaluated_tickets"] > 0
    )

    # Calculate SLA compliance rate
    performance["sla_compliance_rate"] = (

        performance["sla_met"]
        / denominator

    ) * 100

    # Round decimal values
    decimal_columns = [
        "average_resolution_hours",
        "resolution_rate",
        "sla_compliance_rate"
    ]

    performance[decimal_columns] = (
        performance[decimal_columns].round(2)
    )

    # Sort by incident volume
    performance = performance.sort_values(
        by="total_tickets",
        ascending=False
    ).reset_index(drop=True)

    return performance

def analyze_application_performance(df):

    return analyze_group_performance(
        df,
        "application"
    )
def analyze_department_performance(df):

    return analyze_group_performance(
        df,
        "department"
    )

def print_group_report(performance, group_column):

    display = performance[[
        group_column,
        "total_tickets",
        "completed_tickets",
        "overdue_tickets",
        "resolution_rate",
        "average_resolution_hours",
        "sla_compliance_rate"
    ]].rename(columns={

        group_column: "Name",
        "total_tickets": "Total",
        "completed_tickets": "Done",
        "overdue_tickets": "Overdue",
        "resolution_rate": "Res %",
        "average_resolution_hours": "MTTR",
        "sla_compliance_rate": "SLA %"

    })

    print(
        display.to_string(
            index=False,
            na_rep="N/A"
        )
    )



def analyze_application_department_matrix(df):

    # Handle filters with no matching tickets
    if df.empty:

        empty_matrix = pd.DataFrame(
            columns=["Total"]
        )

        empty_matrix.index.name = "department"

        return empty_matrix

    matrix = pd.crosstab(

        df["department"],

        df["application"],

        margins=True,

        margins_name="Total"

    )

    return matrix

def analyze_priority_distribution(df):

    priority_order = [
        "Critical",
        "High",
        "Medium",
        "Low"
    ]

    distribution = (

        df["priority"]

        .value_counts()

        .reindex(
            priority_order,
            fill_value=0
        )

        .rename_axis("priority")

        .reset_index(name="total_tickets")

    )

    return distribution


def analyze_monthly_trends(df):

    df = df.copy()

    now = pd.Timestamp.now()

    # Include tickets with valid creation dates
    df = df[
        df["created_at"].notna()
        & df["created_at"].le(now)
    ].copy()

    # Define the expected output columns
    columns = [
        "month",
        "tickets_created",
        "tickets_resolved",
        "average_resolution_hours",
        "sla_met",
        "sla_breached",
        "sla_compliance_rate",
        "monthly_ticket_balance",
        "estimated_backlog",
        "month_over_month_change",
        "is_partial_month"
    ]

    # Handle an empty dataset
    if df.empty:
        return pd.DataFrame(columns=columns)

    # Identify valid completed tickets
    completed = df[
        df["is_completed"]
        & df["resolution_hours"].notna()
        & df["resolved_at"].le(now)
    ].copy()

    # Create SLA indicators
    completed["sla_met_flag"] = (
        completed["sla_status"] == "Met"
    )

    completed["sla_breached_flag"] = (
        completed["sla_status"] == "Breached"
    )

    # Count tickets created each month
    created = df.groupby(
        "created_month"
    ).agg(
        tickets_created=("ticket_id", "count")
    )

    # Calculate monthly resolution statistics
    resolved = completed.groupby(
        "resolved_month"
    ).agg(

        tickets_resolved=("ticket_id", "count"),

        average_resolution_hours=(
            "resolution_hours", "mean"
        ),

        sla_met=("sla_met_flag", "sum"),

        sla_breached=("sla_breached_flag", "sum")

    )

    # Generate a continuous monthly timeline
    months = pd.period_range(
        start=df["created_month"].min(),
        end=now.to_period("M"),
        freq="M"
    )

    monthly = pd.DataFrame(index=months)

    # Combine created and resolved statistics
    monthly = monthly.join(created)
    monthly = monthly.join(resolved)

    # Replace missing counts with zero
    count_columns = [
        "tickets_created",
        "tickets_resolved",
        "sla_met",
        "sla_breached"
    ]

    monthly[count_columns] = (
        monthly[count_columns]
        .fillna(0)
        .astype(int)
    )

    # Calculate monthly SLA compliance
    evaluated = (
        monthly["sla_met"]
        + monthly["sla_breached"]
    )

    monthly["sla_compliance_rate"] = (
        monthly["sla_met"]
        / evaluated.where(evaluated > 0)
    ) * 100

    # Calculate monthly difference
    monthly["monthly_ticket_balance"] = (
        monthly["tickets_created"]
        - monthly["tickets_resolved"]
    )

    # Estimate cumulative unresolved backlog
    monthly["estimated_backlog"] = (
        monthly["monthly_ticket_balance"].cumsum()
    )

    # Calculate month-over-month volume change
    previous_month = monthly["tickets_created"].shift(1)

    monthly["month_over_month_change"] = (
        (
            monthly["tickets_created"]
            - previous_month
        )
        / previous_month.where(previous_month > 0)
    ) * 100

    # Identify the current, incomplete month
    monthly["is_partial_month"] = (
        monthly.index == now.to_period("M")
    )

    # Round decimal values
    decimal_columns = [
        "average_resolution_hours",
        "sla_compliance_rate",
        "month_over_month_change"
    ]

    monthly[decimal_columns] = (
        monthly[decimal_columns].round(2)
    )

    # Convert monthly index into a regular column
    monthly.index.name = "month"

    monthly = monthly.reset_index()

    # Convert periods to strings for future JSON responses
    monthly["month"] = monthly["month"].astype(str)

    return monthly[columns]


def print_monthly_report(monthly):

    if monthly.empty:
        print("No monthly data available.")
        return

    display = monthly[[
        "month",
        "tickets_created",
        "tickets_resolved",
        "average_resolution_hours",
        "sla_compliance_rate",
        "estimated_backlog",
        "month_over_month_change"
    ]].rename(columns={

        "month": "Month",
        "tickets_created": "New",
        "tickets_resolved": "Done",
        "average_resolution_hours": "MTTR",
        "sla_compliance_rate": "SLA %",
        "estimated_backlog": "Backlog",
        "month_over_month_change": "MoM %"

    })

    print(
        display.to_string(
            index=False,
            na_rep="N/A"
        )
    )

    partial_months = monthly.loc[
        monthly["is_partial_month"],
        "month"
    ]

    if not partial_months.empty:

        print(
            "\nNote: "
            + ", ".join(partial_months)
            + " is an incomplete reporting month."
        )


if __name__ == "__main__":

    # Load and prepare ticket data
    df = load_ticket_data()
    df = prepare_ticket_data(df)
    df = calculate_sla_compliance(df)

    # General performance metrics
    metrics = calculate_performance_metrics(df)

    # SLA performance metrics
    sla_metrics = calculate_sla_metrics(df)

    print("\nCAREIT SUPPORT")
    print("OPERATIONAL PERFORMANCE REPORT")
    print("=" * 50)

    for metric, value in metrics.items():

        label = metric.replace("_", " ").title()
        print(f"{label}: {value}")

    # SLA report
    print("\nSLA PERFORMANCE REPORT")
    print("=" * 50)

    for metric, value in sla_metrics.items():

        label = metric.replace("_", " ").title()
        print(f"{label}: {value}")

    # Overdue ticket report
    print("\nTOP 10 OVERDUE TICKETS")
    print("=" * 50)

    overdue = get_overdue_tickets(df)

    if overdue.empty:

        print("No overdue tickets.")

    else:

        display_overdue = overdue[[
            "ticket_id",
            "priority",
            "status",
            "sla_target_hours",
            "hours_overdue"
        ]].rename(columns={

            "ticket_id": "ID",
            "priority": "Priority",
            "status": "Status",
            "sla_target_hours": "SLA (hrs)",
            "hours_overdue": "Overdue (hrs)"

        })

        print(
            display_overdue.head(10).to_string(
                index=False
            )
        )

    # Application performance
    print("\nAPPLICATION PERFORMANCE")
    print("=" * 50)

    application_performance = (
        analyze_application_performance(df)
    )

    print_group_report(
        application_performance,
        "application"
    )

    # Department performance
    print("\nDEPARTMENT PERFORMANCE")
    print("=" * 50)

    department_performance = (
        analyze_department_performance(df)
    )

    print_group_report(
        department_performance,
        "department"
    )

    # Priority distribution
    print("\nPRIORITY DISTRIBUTION")
    print("=" * 50)

    priority_distribution = (
        analyze_priority_distribution(df)
    )

    print(
        priority_distribution.to_string(
            index=False
        )
    )

    # Validate application and department totals
    print("\nDATA VALIDATION")
    print("=" * 50)

    print(
        "Application totals match:",
        int(application_performance[
            "total_tickets"
        ].sum()) == len(df)
    )

    print(
        "Department totals match:",
        int(department_performance[
            "total_tickets"
        ].sum()) == len(df)
    )

    print(
        "Overdue totals match:",
        int(application_performance[
            "overdue_tickets"
        ].sum()) == sla_metrics["overdue_tickets"]
    )

    print(
        "SLA totals match:",
        int(application_performance[
            "sla_met"
        ].sum()) == sla_metrics["sla_met"]
        and
        int(application_performance[
            "sla_breached"
        ].sum()) == sla_metrics["sla_breached"]
    )


    # Monthly ticket trend analysis
    print("\nMONTHLY TICKET TRENDS")
    print("=" * 50)

    monthly_trends = analyze_monthly_trends(df)

    print_monthly_report(monthly_trends)

    # Monthly data validation
    print("\nMONTHLY DATA VALIDATION")
    print("=" * 50)

    print(
        "Monthly created totals match:",
        int(monthly_trends[
            "tickets_created"
        ].sum()) == metrics["total_tickets"]
    )

    print(
        "Monthly resolved totals match:",
        int(monthly_trends[
            "tickets_resolved"
        ].sum()) == metrics["completed_tickets"]
    )

    print(
        "Monthly SLA met totals match:",
        int(monthly_trends[
            "sla_met"
        ].sum()) == sla_metrics["sla_met"]
    )

    print(
        "Monthly SLA breached totals match:",
        int(monthly_trends[
            "sla_breached"
        ].sum()) == sla_metrics["sla_breached"]
    )

    expected_backlog = (
        metrics["open_tickets"]
        + metrics["in_progress_tickets"]
    )

    final_backlog = (
        int(monthly_trends["estimated_backlog"].iloc[-1])
        if not monthly_trends.empty
        else 0
    )

    print(
        "Final backlog matches:",
        final_backlog == expected_backlog
    )

