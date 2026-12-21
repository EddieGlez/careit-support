
// ==============================
// ANALYTICS DASHBOARD
// ==============================

const analyticsLoading = document.getElementById(
    "analyticsLoading"
);

const analyticsError = document.getElementById(
    "analyticsError"
);

const analyticsContent = document.getElementById(
    "analyticsContent"
);

const refreshAnalyticsButton = document.getElementById(
    "refreshAnalyticsButton"
);

const analyticsKpis = document.getElementById(
    "analyticsKpis"
);



// ==============================
// AI INSIGHTS ELEMENTS
// ==============================

const generateInsightsButton =
    document.getElementById(
        "generateInsightsButton"
    );

const insightsLoading =
    document.getElementById(
        "insightsLoading"
    );

const insightsError =
    document.getElementById(
        "insightsError"
    );

const insightsResults =
    document.getElementById(
        "insightsResults"
    );

// The AI controls may be omitted for read-only users.
const insightsAvailable = Boolean(
    generateInsightsButton && insightsLoading && insightsError && insightsResults
);

let insightsRequestInProgress = false;

let analyticsRevision = 0;


// Store the latest analytics data
let analyticsData = null;


// ==============================
// GLOBAL FILTER STATE
// ==============================

const defaultAnalyticsFilters = {

    date_range: "all",
    application: "",
    department: "",
    priority: "",
    status: ""

};

let activeAnalyticsFilters = {

    ...defaultAnalyticsFilters

};

const analyticsFilterFields = {

    date_range: "analyticsDateRange",

    application: "analyticsApplication",

    department: "analyticsDepartment",

    priority: "analyticsPriority",

    status: "analyticsStatus"

};


// Store chart instances
const charts = {};


// Store sorting preferences for each table

const tableSortState = {

    applicationPerformanceTable: {

        column: "total_tickets",
        ascending: false

    },

    departmentPerformanceTable: {

        column: "total_tickets",
        ascending: false

    }

};


const chartColors = {

    blue: "#2563eb",
    green: "#16a34a",
    red: "#dc2626",
    orange: "#f97316",
    yellow: "#eab308",
    purple: "#8b5cf6",
    gray: "#94a3b8"

};


 
// ==============================
// NUMBER FORMATTING
// ==============================

function formatNumber(value) {

    if (value === null || value === undefined) {

        return "N/A";

    }

    return Number(value).toLocaleString("en-US");

}


function formatPercentage(value) {

    if (value === null || value === undefined) {

        return "N/A";

    }

    return Number(value).toFixed(2) + "%";

}


function formatHours(value) {

    if (value === null || value === undefined) {

        return "N/A";

    }

    return Number(value).toFixed(2) + " hrs";

}


// ==============================
// KPI CARDS
// ==============================

function renderKpis(data) {

    const summary = data.summary;

    const sla = data.sla;

    const backlog =
        summary.open_tickets +
        summary.in_progress_tickets;

    const metrics = [

        {
            label: "Total Tickets",
            value: formatNumber(summary.total_tickets),
            icon: "bi-ticket-perforated",
            color: "blue"
        },

        {
            label: "Resolution Rate",
            value: formatPercentage(summary.resolution_rate),
            icon: "bi-check-circle",
            color: "green"
        },

        {
            label: "SLA Compliance",
            value: formatPercentage(sla.sla_compliance_rate),
            icon: "bi-shield-check",
            color: "orange"
        },

        {
            label: "Overdue Tickets",
            value: formatNumber(sla.overdue_tickets),
            icon: "bi-exclamation-triangle",
            color: "red"
        },

        {
            label: "Current Backlog",
            value: formatNumber(backlog),
            icon: "bi-inboxes",
            color: "blue"
        },

        {
            label: "Average Resolution",
            value: formatHours(
                summary.average_resolution_hours
            ),
            icon: "bi-clock",
            color: "purple"
        },

        {
            label: "Critical Tickets",
            value: formatNumber(summary.critical_tickets),
            icon: "bi-exclamation-circle",
            color: "red"
        },

        {
            label: "AI Adoption Rate",
            value: formatPercentage(summary.ai_adoption_rate),
            icon: "bi-stars",
            color: "purple"
        }

    ];

    analyticsKpis.replaceChildren();

    metrics.forEach(function (metric) {

        const column = document.createElement("div");

        column.className =
            "col-12 col-sm-6 col-xl-3";

        const card = document.createElement("div");

        card.className =
            "analytics-kpi-card h-100";

        const header = document.createElement("div");

        header.className =
            "d-flex justify-content-between align-items-center";

        const label = document.createElement("span");

        label.className = "analytics-kpi-label";

        label.textContent = metric.label;

        const icon = document.createElement("i");

        icon.className =
            `bi ${metric.icon} kpi-${metric.color}`;

        header.append(label, icon);

        const value = document.createElement("div");

        value.className =
            `analytics-kpi-value kpi-${metric.color}`;

        value.textContent = metric.value;

        card.append(header, value);

        column.appendChild(card);

        analyticsKpis.appendChild(column);

    });

}


// ==============================
// CHART MANAGEMENT
// ==============================

function createChart(canvasId, configuration) {

    // Destroy the previous chart before recreating it

    if (charts[canvasId]) {

        charts[canvasId].destroy();

    }

    const canvas = document.getElementById(canvasId);

    charts[canvasId] = new Chart(
        canvas,
        configuration
    );

    return charts[canvasId];

}


// ==============================
// MONTHLY TICKET ACTIVITY
// ==============================

function renderMonthlyTicketsChart(monthly) {

    createChart("monthlyTicketsChart", {

        type: "line",

        data: {

            labels: monthly.map(item =>
                item.month + (item.is_partial_month ? "*" : "")
            ),

            datasets: [

                {
                    label: "Tickets Created",

                    data: monthly.map(
                        item => item.tickets_created
                    ),

                    borderColor: chartColors.blue,

                    backgroundColor: chartColors.blue,

                    tension: 0.25,

                    borderWidth: 2,

                    pointRadius: 4

                },

                {
                    label: "Tickets Resolved",

                    data: monthly.map(
                        item => item.tickets_resolved
                    ),

                    borderColor: chartColors.green,

                    backgroundColor: chartColors.green,

                    tension: 0.25,

                    borderWidth: 2,

                    pointRadius: 4

                }

            ]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            interaction: {

                mode: "index",

                intersect: false

            },

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }

                }

            },

            plugins: {

                legend: {
                    position: "bottom"
                }

            }

        }

    });

}


// ==============================
// SLA DISTRIBUTION
// ==============================

function renderSlaChart(sla) {

    createChart("slaChart", {

        type: "doughnut",

        data: {

            labels: [

                "Met",
                "Breached",
                "Within SLA",
                "Overdue",
                "Unknown"

            ],

            datasets: [{

                data: [

                    sla.sla_met,
                    sla.sla_breached,
                    sla.within_sla,
                    sla.overdue_tickets,
                    sla.unknown_sla

                ],

                backgroundColor: [

                    chartColors.green,
                    chartColors.orange,
                    chartColors.blue,
                    chartColors.red,
                    chartColors.gray

                ],

                borderWidth: 2,

                borderColor: "#ffffff"

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            cutout: "65%",

            plugins: {

                legend: {

                    position: "bottom"

                }

            }

        }

    });

}


// ==============================
// PRIORITY DISTRIBUTION
// ==============================

function renderPriorityChart(priority) {

    const priorityColors = {

        Critical: chartColors.red,

        High: chartColors.orange,

        Medium: chartColors.yellow,

        Low: chartColors.blue

    };

    createChart("priorityChart", {

        type: "bar",

        data: {

            labels: priority.map(
                item => item.priority
            ),

            datasets: [{

                label: "Total Tickets",

                data: priority.map(
                    item => item.total_tickets
                ),

                backgroundColor: priority.map(
                    item => priorityColors[item.priority]
                        || chartColors.gray
                ),

                borderRadius: 6

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }

                }

            },

            plugins: {

                legend: {
                    display: false
                }

            }

        }

    });

}


// ==============================
// APPLICATION INCIDENTS
// ==============================

function renderApplicationChart(applications) {

    createChart("applicationChart", {

        type: "bar",

        data: {

            labels: applications.map(
                item => item.application
            ),

            datasets: [

                {
                    label: "Total Tickets",

                    data: applications.map(
                        item => item.total_tickets
                    ),

                    backgroundColor: chartColors.blue,

                    borderRadius: 5

                },

                {
                    label: "Completed Tickets",

                    data: applications.map(
                        item => item.completed_tickets
                    ),

                    backgroundColor: chartColors.green,

                    borderRadius: 5

                },

                {
                    label: "Overdue Tickets",

                    data: applications.map(
                        item => item.overdue_tickets
                    ),

                    backgroundColor: chartColors.red,

                    borderRadius: 5

                }

            ]

        },

        options: {

            indexAxis: "y",

            responsive: true,

            maintainAspectRatio: false,

            scales: {

                x: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }

                }

            },

            plugins: {

                legend: {
                    position: "bottom"
                }

            }

        }

    });

}


// ==============================
// MONTHLY SLA COMPLIANCE
// ==============================

function renderMonthlySlaChart(monthly) {

    createChart("monthlySlaChart", {

        type: "line",

        data: {

            labels: monthly.map(
                item => item.month
                    + (item.is_partial_month ? "*" : "")
            ),

            datasets: [{

                label: "SLA Compliance",

                data: monthly.map(
                    item => item.sla_compliance_rate
                ),

                borderColor: chartColors.green,

                backgroundColor: chartColors.green,

                borderWidth: 2,

                tension: 0.25,

                spanGaps: false

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            scales: {

                y: {

                    min: 0,

                    max: 100,

                    ticks: {

                        callback: value => value + "%"

                    }

                }

            },

            plugins: {

                legend: {
                    display: false
                },

                tooltip: {

                    callbacks: {

                        label: context =>
                            formatPercentage(context.parsed.y)

                    }

                }

            }

        }

    });

}


// ==============================
// MEAN TIME TO RESOLVE
// ==============================

function renderResolutionTimeChart(monthly) {

    createChart("resolutionTimeChart", {

        type: "bar",

        data: {

            labels: monthly.map(
                item => item.month
                    + (item.is_partial_month ? "*" : "")
            ),

            datasets: [{

                label: "Average Resolution Hours",

                data: monthly.map(
                    item => item.average_resolution_hours
                ),

                backgroundColor: chartColors.purple,

                borderRadius: 5

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            scales: {

                y: {

                    beginAtZero: true,

                    title: {

                        display: true,

                        text: "Hours"

                    }

                }

            },

            plugins: {

                legend: {
                    display: false
                },

                tooltip: {

                    callbacks: {

                        label: context =>
                            formatHours(context.parsed.y)

                    }

                }

            }

        }

    });

}


// ==============================
// ESTIMATED BACKLOG
// ==============================

function renderBacklogChart(monthly) {

    createChart("backlogChart", {

        type: "line",

        data: {

            labels: monthly.map(
                item => item.month
                    + (item.is_partial_month ? "*" : "")
            ),

            datasets: [{

                label: "Estimated Backlog",

                data: monthly.map(
                    item => item.estimated_backlog
                ),

                borderColor: chartColors.purple,

                backgroundColor: "rgba(139, 92, 246, 0.12)",

                borderWidth: 2,

                tension: 0.25,

                fill: true

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            scales: {

                y: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    }

                }

            },

            plugins: {

                legend: {
                    display: false
                }

            }

        }

    });

}




// ==============================
// TABLE HELPER FUNCTIONS
// ==============================

function appendTableCell(row, value, className = "") {

    const cell = document.createElement("td");

    cell.textContent = value;

    if (className) {

        cell.className = className;

    }

    row.appendChild(cell);

    return cell;

}


function getSlaClass(value) {

    if (value === null || value === undefined) {

        return "text-secondary";

    }

    if (value >= 80) {

        return "text-success fw-semibold";

    }

    if (value >= 60) {

        return "sla-warning fw-semibold";

    }

    return "text-danger fw-semibold";

}


function showEmptyTable(tableBody, columnCount, message) {

    const row = document.createElement("tr");

    const cell = document.createElement("td");

    cell.colSpan = columnCount;

    cell.className = "text-center text-secondary py-4";

    cell.textContent = message;

    row.appendChild(cell);

    tableBody.appendChild(row);

}


// ==============================
// RENDER AI OPERATIONAL INSIGHTS
// ==============================

function renderOperationalInsights(data) {

    if (!insightsAvailable) return;

    const insights = data.insights;

    insightsResults.replaceChildren();


    // Analytical scope

    const metadata = document.createElement("div");

    metadata.className = "insight-metadata";

    metadata.textContent =

        `Analyzed ${formatNumber(data.total_tickets)} tickets`

        + ` | Model: ${data.model}`;

    insightsResults.appendChild(metadata);


    // Overall assessment

    const assessment = document.createElement("div");

    assessment.className = "insight-assessment";

    assessment.textContent =

        "Overall Assessment: " +

        insights.overall_assessment;

    insightsResults.appendChild(assessment);


    // Executive summary

    const summarySection = createInsightSection(
        "Executive Summary"
    );

    appendInsightParagraph(

        summarySection,

        insights.executive_summary

    );

    insightsResults.appendChild(summarySection);


    // Key findings

    const findingsSection = createInsightSection(
        "Key Findings"
    );

    if (insights.key_findings.length > 0) {

        appendInsightList(

            findingsSection,

            insights.key_findings

        );

    } else {

        appendInsightParagraph(

            findingsSection,

            "No significant findings identified."

        );

    }

    insightsResults.appendChild(findingsSection);


    // Operational risks

    const riskSection = createInsightSection(
        "Operational Risks"
    );

    if (insights.risks.length === 0) {

        appendInsightParagraph(

            riskSection,

            "No specific operational risks identified."

        );

    }

    insights.risks.forEach(risk => {

        const item = document.createElement("div");

        item.className = "insight-item";

        const header = document.createElement("div");

        header.className =

            "d-flex justify-content-between " +

            "align-items-center gap-2 mb-2";

        const title = document.createElement("strong");

        title.textContent = risk.title;

        header.append(

            title,

            createSeverityLabel(risk.severity)

        );

        item.appendChild(header);

        appendInsightParagraph(

            item,

            "Evidence: " + risk.evidence

        );

        appendInsightParagraph(

            item,

            "Potential impact: " + risk.potential_impact

        );

        riskSection.appendChild(item);

    });

    insightsResults.appendChild(riskSection);


    // Recommended actions

    const actionSection = createInsightSection(
        "Recommended Actions"
    );

    if (insights.recommendations.length === 0) {

        appendInsightParagraph(

            actionSection,

            "No specific recommendations provided."

        );

    }

    insights.recommendations.forEach(action => {

        const item = document.createElement("div");

        item.className = "insight-item";

        const header = document.createElement("div");

        header.className =

            "d-flex justify-content-between " +

            "align-items-center gap-2 mb-2";

        const title = document.createElement("strong");

        title.textContent = action.title;

        header.append(

            title,

            createSeverityLabel(action.priority)

        );

        item.appendChild(header);

        appendInsightParagraph(

            item,

            action.rationale

        );

        appendInsightList(

            item,

            action.action_steps,

            true

        );

        actionSection.appendChild(item);

    });

    insightsResults.appendChild(actionSection);


    // Analytical limitations

    const limitationSection = createInsightSection(
        "Analytical Limitations"
    );

    appendInsightList(

        limitationSection,

        insights.limitations

    );

    insightsResults.appendChild(limitationSection);


    // Display complete result

    insightsResults.classList.remove("d-none");

}


// ==============================
// AI INSIGHTS STATE
// ==============================

function updateInsightsButton() {

    if (!generateInsightsButton) return;

    generateInsightsButton.disabled =

        !insightsAvailable ||

        insightsRequestInProgress ||

        refreshAnalyticsButton.disabled ||

        !analyticsData ||

        analyticsData.summary.total_tickets === 0;

}


function resetOperationalInsights() {

    analyticsRevision += 1;

    insightsResults?.replaceChildren();
    insightsResults?.classList.add("d-none");
    insightsError?.classList.add("d-none");
    insightsLoading?.classList.add("d-none");

    if (generateInsightsButton) generateInsightsButton.disabled = true;

}


// ==============================
// GENERATE AI INSIGHTS
// ==============================

async function generateOperationalInsights() {

    if (

        !insightsAvailable ||

        refreshAnalyticsButton.disabled ||

        insightsRequestInProgress ||

        !analyticsData ||

        analyticsData.summary.total_tickets === 0

    ) {

        return;

    }


    // Capture current dashboard revision

    const requestRevision = analyticsRevision;


    // Set loading state

    insightsRequestInProgress = true;

    updateInsightsButton();

    insightsError.classList.add("d-none");

    insightsResults.classList.add("d-none");

    insightsResults.replaceChildren();

    insightsLoading.classList.remove("d-none");


    try {

        // Reuse the currently applied global filters

        const url = buildAnalyticsUrl().replace(

            "/api/analytics/dashboard",

            "/api/analytics/insights"

        );


        const response = await fetch(url, {

            method: "POST",

            cache: "no-store"

        });


        const result = await response.json();


        if (!response.ok) {

            throw new Error(

                result.error ||

                "Unable to generate AI insights."

            );

        }


        // Ignore results for an outdated dashboard

        if (requestRevision !== analyticsRevision) {

            return;

        }


        // Display structured response

        renderOperationalInsights(result);


    } catch (error) {

        console.error(

            "Operational insights error:",

            error

        );


        if (requestRevision === analyticsRevision) {

            insightsError.textContent = error.message;

            insightsError.classList.remove("d-none");

        }


    } finally {

        insightsRequestInProgress = false;

        insightsLoading.classList.add("d-none");

        updateInsightsButton();

    }

}



// ==============================
// DATA SORTING
// ==============================

function sortTableData(data, column, ascending) {

    return [...data].sort((a, b) => {

        const valueA = a[column];

        const valueB = b[column];

        const missingA =
            valueA === null || valueA === undefined;

        const missingB =
            valueB === null || valueB === undefined;

        // Always place missing values last

        if (missingA && missingB) return 0;

        if (missingA) return 1;

        if (missingB) return -1;

        let comparison;

        if (
            typeof valueA === "string" &&
            typeof valueB === "string"
        ) {

            comparison = valueA.localeCompare(valueB);

        } else {

            comparison =
                Number(valueA) - Number(valueB);

        }

        return ascending
            ? comparison
            : -comparison;

    });

}


// ==============================
// PERFORMANCE TABLES
// ==============================

function renderPerformanceTable(tableId, data, nameField) {

    const table = document.getElementById(tableId);

    const tableBody = table.querySelector("tbody");

    const state = tableSortState[tableId];

    const sortedData = sortTableData(
        data,
        state.column,
        state.ascending
    );

    tableBody.replaceChildren();

    // Update sorting indicators

    table.querySelectorAll("th[data-sort]").forEach(header => {

        header.classList.remove(
            "sort-asc",
            "sort-desc"
        );

        header.removeAttribute("aria-sort");

        if (header.dataset.sort === state.column) {

            header.classList.add(
                state.ascending
                    ? "sort-asc"
                    : "sort-desc"
            );

            header.setAttribute(
                "aria-sort",
                state.ascending
                    ? "ascending"
                    : "descending"
            );

        }

    });

    if (sortedData.length === 0) {

        showEmptyTable(
            tableBody,
            9,
            "No performance data available."
        );

        return;

    }

    sortedData.forEach(item => {

        const row = document.createElement("tr");

        appendTableCell(
            row,
            item[nameField],
            "fw-medium"
        );

        appendTableCell(
            row,
            formatNumber(item.total_tickets)
        );

        appendTableCell(
            row,
            formatNumber(item.completed_tickets),
            "text-success"
        );

        appendTableCell(
            row,
            formatNumber(item.unresolved_tickets)
        );

        appendTableCell(
            row,
            formatNumber(item.critical_tickets),
            item.critical_tickets > 0
                ? "text-danger fw-semibold"
                : ""
        );

        appendTableCell(
            row,
            formatNumber(item.overdue_tickets),
            item.overdue_tickets > 0
                ? "text-danger"
                : ""
        );

        appendTableCell(
            row,
            formatHours(item.average_resolution_hours)
        );

        appendTableCell(
            row,
            formatPercentage(item.resolution_rate)
        );

        appendTableCell(
            row,
            formatPercentage(item.sla_compliance_rate),
            getSlaClass(item.sla_compliance_rate)
        );

        tableBody.appendChild(row);

    });

}


function initializeTableSorting(
    tableId,
    dataKey,
    nameField
) {

    const table = document.getElementById(tableId);

    table.querySelectorAll("th[data-sort]").forEach(header => {

        header.tabIndex = 0;

        function handleSort() {

            if (!analyticsData) return;

            const column = header.dataset.sort;

            const state = tableSortState[tableId];

            if (state.column === column) {

                state.ascending = !state.ascending;

            } else {

                state.column = column;

                state.ascending = column === nameField;

            }

            renderPerformanceTable(
                tableId,
                analyticsData[dataKey],
                nameField
            );

        }

        header.addEventListener("click", handleSort);

        header.addEventListener("keydown", event => {

            if (event.key === "Enter" || event.key === " ") {

                event.preventDefault();

                handleSort();

            }

        });

    });

}


// ==============================
// OVERDUE INCIDENT FILTERING
// ==============================

function filterOverdueTickets(tickets) {

    const search = document.getElementById(
        "overdueSearch"
    ).value.trim().toLowerCase();

    const priority = document.getElementById(
        "overduePriority"
    ).value;

    const status = document.getElementById(
        "overdueStatus"
    ).value;

    const sortBy = document.getElementById(
        "overdueSort"
    ).value;

    const priorityOrder = {

        Critical: 1,
        High: 2,
        Medium: 3,
        Low: 4

    };

    const filtered = tickets.filter(ticket => {

        const searchableText = [

            ticket.ticket_id,
            ticket.title,
            ticket.application,
            ticket.department

        ].join(" ").toLowerCase();

        const matchesSearch =
            !search || searchableText.includes(search);

        const matchesPriority =
            !priority || ticket.priority === priority;

        const matchesStatus =
            !status || ticket.status === status;

        return (
            matchesSearch &&
            matchesPriority &&
            matchesStatus
        );

    });

    filtered.sort((a, b) => {

        if (sortBy === "hours") {

            return b.hours_overdue - a.hours_overdue;

        }

        const rankA = priorityOrder[a.priority] ?? 99;

        const rankB = priorityOrder[b.priority] ?? 99;

        return (
            rankA - rankB ||
            b.hours_overdue - a.hours_overdue
        );

    });

    return filtered;

}


function getPriorityClass(priority) {

    const classes = {

        Critical: "priority-critical",
        High: "priority-high",
        Medium: "priority-medium",
        Low: "priority-low"

    };

    return classes[priority] || "priority-unknown";

}


// ==============================
// OVERDUE INCIDENT QUEUE
// ==============================

function renderOverdueQueue(tickets) {

    const tableBody = document.querySelector(
        "#overdueTicketsTable tbody"
    );

    const filteredTickets = filterOverdueTickets(tickets);

    tableBody.replaceChildren();

    document.getElementById(
        "overdueCount"
    ).textContent =

        `Showing ${filteredTickets.length} ` +
        `of ${tickets.length} overdue tickets`;

    if (filteredTickets.length === 0) {

        showEmptyTable(
            tableBody,
            9,
            "No overdue tickets match the selected filters."
        );

        return;

    }

    filteredTickets.forEach(ticket => {

        const row = document.createElement("tr");

        appendTableCell(
            row,
            `#${ticket.ticket_id}`,
            "fw-medium"
        );

        appendTableCell(row, ticket.title);

        appendTableCell(row, ticket.application);

        appendTableCell(row, ticket.department);


        // Priority indicator

        const priorityCell = document.createElement("td");

        const priorityLabel = document.createElement("span");

        priorityLabel.className =
            "priority-label " +
            getPriorityClass(ticket.priority);

        priorityLabel.textContent = ticket.priority;

        priorityCell.appendChild(priorityLabel);

        row.appendChild(priorityCell);


        // Status and SLA information

        appendTableCell(row, ticket.status);

        appendTableCell(
            row,
            formatHours(ticket.sla_target_hours)
        );

        appendTableCell(
            row,
            formatHours(ticket.hours_overdue),
            "text-danger fw-semibold"
        );


        // Ticket details link

        const actionCell = document.createElement("td");

        const link = document.createElement("a");

        link.href = "/tickets/" +
            encodeURIComponent(ticket.ticket_id);

        link.className =
            "btn btn-sm btn-outline-primary";

        link.textContent = "View";

        actionCell.appendChild(link);

        row.appendChild(actionCell);

        tableBody.appendChild(row);

    });

}


function initializeOverdueFilters() {

    const search = document.getElementById(
        "overdueSearch"
    );

    const priority = document.getElementById(
        "overduePriority"
    );

    const status = document.getElementById(
        "overdueStatus"
    );

    const sort = document.getElementById(
        "overdueSort"
    );

    function updateQueue() {

        if (analyticsData) {

            renderOverdueQueue(
                analyticsData.overdue
            );

        }

    }

    search.addEventListener(
        "input",
        updateQueue
    );

    priority.addEventListener(
        "change",
        updateQueue
    );

    status.addEventListener(
        "change",
        updateQueue
    );

    sort.addEventListener(
        "change",
        updateQueue
    );

    document.getElementById(
        "resetOverdueFilters"
    ).addEventListener("click", () => {

        search.value = "";

        priority.value = "";

        status.value = "";

        sort.value = "priority";

        updateQueue();

    });

}


// ==============================
// INCIDENT HEATMAP
// ==============================

function renderIncidentHeatmap(matrix) {

    const container = document.getElementById(
        "heatmapContainer"
    );

    const details = document.getElementById(
        "heatmapDetails"
    );

    container.replaceChildren();

    details.textContent =
        "Select a cell to inspect its incident count.";

    if (!matrix || matrix.length === 0) {

        container.textContent =
            "No incident matrix data available.";

        return;

    }


    // Identify application columns

    const applications = Object.keys(
        matrix[0]
    ).filter(key =>

        key !== "department" &&
        key !== "Total"

    );


    // Exclude the total row when calculating color intensity

    const departmentRows = matrix.filter(
        row => row.department !== "Total"
    );


    // Determine the highest individual cell value

    const maxValue = Math.max(

        1,

        ...departmentRows.flatMap(row =>

            applications.map(application =>

                Number(row[application] || 0)

            )

        )

    );


    // Create table

    const table = document.createElement("table");

    table.className = "table heatmap-table";

    const head = document.createElement("thead");

    const headerRow = document.createElement("tr");

    const headers = [
        "Department",
        ...applications,
        "Total"
    ];

    headers.forEach(label => {

        const th = document.createElement("th");

        th.scope = "col";

        th.textContent = label;

        headerRow.appendChild(th);

    });

    head.appendChild(headerRow);

    table.appendChild(head);


    // Generate department rows

    const body = document.createElement("tbody");

    matrix.forEach(item => {

        const row = document.createElement("tr");

        const isTotalRow =
            item.department === "Total";

        const nameCell = document.createElement("th");

        nameCell.scope = "row";

        nameCell.textContent = item.department;

        row.appendChild(nameCell);


        applications.forEach(application => {

            const value =
                Number(item[application] || 0);

            const cell = document.createElement("td");

            if (isTotalRow) {

                cell.textContent = formatNumber(value);

                cell.className = "heatmap-total";

            } else {

                const intensity = value / maxValue;

                const opacity =
                    0.05 + intensity * 0.90;

                const button =
                    document.createElement("button");

                button.type = "button";

                button.className = "heatmap-cell";

                button.textContent =
                    formatNumber(value);

                button.style.backgroundColor =
                    `rgba(37, 99, 235, ${opacity})`;

                button.style.color =
                    intensity >= 0.55
                        ? "#ffffff"
                        : "#1e293b";

                const description =

                    `${item.department} — ` +
                    `${application}: ${value} incidents`;

                button.title = description;

                button.setAttribute(
                    "aria-label",
                    description
                );

                button.addEventListener("click", () => {

                    details.textContent = description;

                });

                cell.appendChild(button);

            }

            row.appendChild(cell);

        });


        // Department total

        appendTableCell(
            row,
            formatNumber(item.Total),
            "heatmap-total"
        );

        if (isTotalRow) {

            row.classList.add("heatmap-total-row");

        }

        body.appendChild(row);

    });

    table.appendChild(body);

    container.appendChild(table);

}


// ==============================
// GLOBAL FILTER OPTIONS
// ==============================

function populateFilterSelect(
    selectId,
    values,
    defaultLabel
) {

    const select = document.getElementById(
        selectId
    );

    const previousValue = select.value;

    select.replaceChildren();

    const defaultOption = document.createElement(
        "option"
    );

    defaultOption.value = "";

    defaultOption.textContent = defaultLabel;

    select.appendChild(defaultOption);

    values.forEach(value => {

        const option = document.createElement(
            "option"
        );

        option.value = value;

        option.textContent = value;

        select.appendChild(option);

    });

    if (values.includes(previousValue)) {

        select.value = previousValue;

    }

}


async function loadAnalyticsFilterOptions() {

    const response = await fetch(
        "/api/analytics/filters",
        {
            cache: "no-store"
        }
    );

    if (!response.ok) {

        throw new Error(
            "Unable to load dashboard filter options."
        );

    }

    const options = await response.json();

    populateFilterSelect(
        "analyticsApplication",
        options.applications,
        "All Applications"
    );

    populateFilterSelect(
        "analyticsDepartment",
        options.departments,
        "All Departments"
    );

    populateFilterSelect(
        "analyticsPriority",
        options.priorities,
        "All Priorities"
    );

    populateFilterSelect(
        "analyticsStatus",
        options.statuses,
        "All Statuses"
    );

}


// ==============================
// READ GLOBAL FILTERS
// ==============================

function readAnalyticsFilters() {

    const filters = {};

    Object.entries(
        analyticsFilterFields
    ).forEach(([key, elementId]) => {

        filters[key] = document.getElementById(
            elementId
        ).value;

    });

    return filters;

}


// ==============================
// BUILD ANALYTICS REQUEST URL
// ==============================

function buildAnalyticsUrl() {

    const params = new URLSearchParams();

    Object.entries(
        activeAnalyticsFilters
    ).forEach(([key, value]) => {

        if (
            value &&
            value !== defaultAnalyticsFilters[key]
        ) {

            params.set(key, value);

        }

    });

    const queryString = params.toString();

    return "/api/analytics/dashboard" +

        (queryString ? `?${queryString}` : "");

}


// ==============================
// ACTIVE FILTER SUMMARY
// ==============================

function renderActiveAnalyticsFilters(totalTickets) {

    const container = document.getElementById(
        "activeAnalyticsFilters"
    );

    const periodLabels = {

        all: "All Time",

        "30": "Last 30 Days",

        "90": "Last 90 Days",

        "180": "Last 180 Days",

        year: "This Year"

    };

    const labels = [

        activeAnalyticsFilters.date_range !== "all"

            ? periodLabels[
                activeAnalyticsFilters.date_range
            ]

            : "",

        activeAnalyticsFilters.application,

        activeAnalyticsFilters.department,

        activeAnalyticsFilters.priority,

        activeAnalyticsFilters.status

    ].filter(Boolean);

    container.replaceChildren();

    const summary = document.createElement("span");

    summary.className = "fw-medium";

    summary.textContent =

        `Showing ${formatNumber(totalTickets)} tickets`;

    container.appendChild(summary);

    if (labels.length === 0) {

        const allLabel = document.createElement("span");

        allLabel.className = "analytics-filter-tag";

        allLabel.textContent = "No active filters";

        container.appendChild(allLabel);

        return;

    }

    labels.forEach(label => {

        const tag = document.createElement("span");

        tag.className = "analytics-filter-tag";

        tag.textContent = label;

        container.appendChild(tag);

    });

}


// ==============================
// GLOBAL FILTER EVENTS
// ==============================

function initializeAnalyticsFilters() {

    const form = document.getElementById(
        "analyticsFilterForm"
    );

    const resetButton = document.getElementById(
        "resetAnalyticsFilters"
    );

    form.addEventListener("submit", event => {

        event.preventDefault();

        activeAnalyticsFilters =
            readAnalyticsFilters();

        loadAnalytics();

    });


    resetButton.addEventListener("click", () => {

        Object.entries(
            analyticsFilterFields
        ).forEach(([key, elementId]) => {

            document.getElementById(
                elementId
            ).value = defaultAnalyticsFilters[key];

        });

        activeAnalyticsFilters = {

            ...defaultAnalyticsFilters

        };

        loadAnalytics();

    });

}



// ==============================
// AI INSIGHTS HELPERS
// ==============================

function createInsightSection(title) {

    const section = document.createElement("div");

    section.className = "insight-section";

    const heading = document.createElement("h6");

    heading.textContent = title;

    heading.className = "insight-section-title";

    section.appendChild(heading);

    return section;

}


function appendInsightParagraph(container, text) {

    const paragraph = document.createElement("p");

    paragraph.className = "insight-text";

    paragraph.textContent = text;

    container.appendChild(paragraph);

}


function appendInsightList(
    container,
    items,
    ordered = false
) {

    const list = document.createElement(

        ordered ? "ol" : "ul"

    );

    list.className = "insight-list";

    items.forEach(item => {

        const listItem = document.createElement("li");

        listItem.textContent = item;

        list.appendChild(listItem);

    });

    container.appendChild(list);

}


function createSeverityLabel(severity) {

    const label = document.createElement("span");

    label.className =

        "priority-label " +

        getPriorityClass(severity);

    label.textContent = severity;

    return label;

}


// ==============================
// LOAD ANALYTICS DATA
// ==============================

async function loadAnalytics() {

    const emptyMessage = document.getElementById(
        "analyticsEmpty"
    );

    const applyButton = document.getElementById(
        "applyAnalyticsFilters"
    );

    const resetButton = document.getElementById(
        "resetAnalyticsFilters"
    );

    const filterControls = Object.values(
        analyticsFilterFields
    ).map(id => document.getElementById(id));


    // Prevent simultaneous requests

    if (refreshAnalyticsButton.disabled) {

        return;

    }

    // Clear outdated AI insights
    resetOperationalInsights();


    // Set loading state

    analyticsLoading.classList.remove("d-none");

    analyticsError.classList.add("d-none");

    analyticsContent.classList.add("d-none");

    emptyMessage.classList.add("d-none");

    refreshAnalyticsButton.disabled = true;

    applyButton.disabled = true;

    resetButton.disabled = true;

    filterControls.forEach(control => {

        control.disabled = true;

    });


    try {

        // Build request URL with active filters

        const url = buildAnalyticsUrl();

        const response = await fetch(
            url,
            {
                cache: "no-store"
            }
        );

        if (!response.ok) {

            const errorData = await response.json()
                .catch(() => ({}));

            throw new Error(

                errorData.error ||

                `Unable to retrieve analytics. HTTP ${response.status}`

            );

        }

        analyticsData = await response.json();

        if (typeof Chart === "undefined") {

            throw new Error(
                "Chart.js could not be loaded."
            );

        }


        // Display the active filters

        renderActiveAnalyticsFilters(
            analyticsData.summary.total_tickets
        );


        // Make dashboard content visible

        analyticsContent.classList.remove("d-none");


        // Render KPI cards

        renderKpis(analyticsData);


        // Render all seven charts

        renderMonthlyTicketsChart(
            analyticsData.monthly
        );

        renderSlaChart(
            analyticsData.sla
        );

        renderPriorityChart(
            analyticsData.priority
        );

        renderApplicationChart(
            analyticsData.applications
        );

        renderMonthlySlaChart(
            analyticsData.monthly
        );

        renderResolutionTimeChart(
            analyticsData.monthly
        );

        renderBacklogChart(
            analyticsData.monthly
        );


        // Render performance tables

        renderPerformanceTable(

            "applicationPerformanceTable",

            analyticsData.applications,

            "application"

        );

        renderPerformanceTable(

            "departmentPerformanceTable",

            analyticsData.departments,

            "department"

        );


        // Render overdue incident queue

        renderOverdueQueue(
            analyticsData.overdue
        );


        // Render incident heatmap

        renderIncidentHeatmap(
            analyticsData.matrix
        );


        // Display empty-results notification

        if (analyticsData.summary.total_tickets === 0) {

            emptyMessage.classList.remove(
                "d-none"
            );

        }


        // Last successful refresh

        document.getElementById(
            "analyticsLastUpdated"
        ).textContent =

            "Last updated: " +

            new Date().toLocaleString();


    } catch (error) {

        console.error(
            "Analytics error:",
            error
        );

        analyticsData = null;

        analyticsContent.classList.add("d-none");

        analyticsError.textContent = error.message;

        analyticsError.classList.remove("d-none");

        emptyMessage.classList.add("d-none");

        document.getElementById(
            "activeAnalyticsFilters"
        ).textContent =

            "Analytics could not be loaded.";


    } finally {

        // Restore all controls

        analyticsLoading.classList.add("d-none");

        refreshAnalyticsButton.disabled = false;

        applyButton.disabled = false;

        resetButton.disabled = false;

        filterControls.forEach(control => {

            control.disabled = false;

        });

        updateInsightsButton();

    }

}


// ==============================
// INITIALIZATION
// ==============================


// ==============================
// INITIALIZATION
// ==============================

async function initializeAnalyticsDashboard() {

    try {

        await loadAnalyticsFilterOptions();

        initializeTableSorting(

            "applicationPerformanceTable",

            "applications",

            "application"

        );

        initializeTableSorting(

            "departmentPerformanceTable",

            "departments",

            "department"

        );

        initializeOverdueFilters();

        initializeAnalyticsFilters();


        // Refresh analytics

        refreshAnalyticsButton.addEventListener(

            "click",

            loadAnalytics

        );


        // Generate AI operational insights

        if (insightsAvailable) {
            generateInsightsButton.addEventListener(
                "click",
                generateOperationalInsights
            );
        } else if (generateInsightsButton) {
            generateInsightsButton.disabled = true;
        }


        // Initial dashboard load

        await loadAnalytics();


    } catch (error) {

        console.error(

            "Dashboard initialization error:",

            error

        );

        analyticsLoading.classList.add("d-none");

        analyticsError.textContent = error.message;

        analyticsError.classList.remove("d-none");

    }

}

initializeAnalyticsDashboard();

