
const form = document.getElementById("createTicketForm");

const submitButton = document.getElementById("submitButton");

const formMessage = document.getElementById("formMessage");


function showMessage(message, type) {

    formMessage.textContent = message;

    formMessage.className = `alert alert-${type}`;

}


form.addEventListener("submit", async function (event) {

    // Prevent the default HTML form submission
    event.preventDefault();

    const ticketData = {

        title: document.getElementById("title").value.trim(),

        application_id: Number(
            document.getElementById("application_id").value
        ),

        department_id: Number(
            document.getElementById("department_id").value
        ),

        description: document.getElementById("description").value.trim(),

        priority: document.getElementById("priority").value

    };

    submitButton.disabled = true;
    submitButton.textContent = "Creating ticket...";

    formMessage.classList.add("d-none");

    let ticketCreated = false;

    try {

        const response = await window.csrfFetch("/api/tickets", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(ticketData)

        });

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.error || "Unable to create ticket"
            );

        }

        ticketCreated = true;

        showMessage(
            `Ticket #${result.ticket_id} created successfully!`,
            "success"
        );

        form.reset();

        // Redirect to the ticket management page
        setTimeout(function () {

            window.location.href = "/tickets";

        }, 1200);

    } catch (error) {

        showMessage(
            error.message || "An unexpected error occurred",
            "danger"
        );

    } finally {

        if (!ticketCreated) {
            submitButton.disabled = false;
            submitButton.textContent = "Create Ticket";
        }

    }

});



// ==============================
// AI-ASSISTED TICKET CREATION
// ==============================

const analyzeButton = document.getElementById(
    "analyzeButton"
);

const aiMessage = document.getElementById(
    "aiMessage"
);

const aiResults = document.getElementById(
    "aiResults"
);

const usePriorityButton = document.getElementById(
    "usePriorityButton"
);

let suggestedPriority = null;


// Display AI messages

function showAiMessage(message, type) {

    aiMessage.textContent = message;

    aiMessage.className = `alert alert-${type} mt-3`;

}


// Retrieve current form information

function getAnalysisData() {

    return {

        title: document.getElementById("title").value.trim(),

        description: document.getElementById(
            "description"
        ).value.trim(),

        application_id: Number(
            document.getElementById("application_id").value
        ),

        department_id: Number(
            document.getElementById("department_id").value
        )

    };

}


// Analyze the new ticket

analyzeButton.addEventListener("click", async function () {

    if (!form.reportValidity()) {
        return;
    }

    const ticketData = getAnalysisData();

    if (!ticketData.title || !ticketData.description) {

        showAiMessage(
            "Please complete the title and description.",
            "warning"
        );

        return;

    }

    analyzeButton.disabled = true;
    submitButton.disabled = true;

    analyzeButton.textContent = "Analyzing ticket...";

    aiMessage.classList.add("d-none");
    aiResults.classList.add("d-none");

    suggestedPriority = null;

    try {

        const response = await window.csrfFetch("/api/ai/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(ticketData)

        });

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.error || "AI analysis failed"
            );

        }

        // Check whether the user edited the form
        // while the AI request was processing

        if (
            JSON.stringify(ticketData) !==
            JSON.stringify(getAnalysisData())
        ) {

            showAiMessage(
                "Ticket information changed. Please analyze again.",
                "warning"
            );

            return;

        }

        const analysis = result.analysis;

        suggestedPriority = analysis.suggested_priority;

        document.getElementById("aiCategory").textContent =
            analysis.category;

        document.getElementById("aiPriority").textContent =
            analysis.suggested_priority;

        document.getElementById("aiReasoning").textContent =
            analysis.reasoning;

        const recommendationList = document.getElementById(
            "aiRecommendations"
        );

        recommendationList.replaceChildren();

        analysis.recommendations.forEach(function (step) {

            const listItem = document.createElement("li");

            listItem.textContent = step;

            recommendationList.appendChild(listItem);

        });

        aiResults.classList.remove("d-none");

        showAiMessage(
            "AI analysis completed successfully.",
            "success"
        );

    } catch (error) {

        showAiMessage(error.message, "danger");

    } finally {

        analyzeButton.disabled = false;
        submitButton.disabled = false;

        analyzeButton.textContent = "Analyze with AI";

    }

});


// Accept the suggested priority

usePriorityButton.addEventListener("click", function () {

    if (suggestedPriority) {

        document.getElementById("priority").value =
            suggestedPriority;

        showAiMessage(
            "Suggested priority selected. Review before submitting.",
            "info"
        );

    }

});


// Clear recommendations when incident information changes

["title", "description", "application_id", "department_id"]
    .forEach(function (fieldId) {

        document.getElementById(fieldId)
            .addEventListener("input", function () {

                suggestedPriority = null;

                aiResults.classList.add("d-none");
                aiMessage.classList.add("d-none");

            });

    });
