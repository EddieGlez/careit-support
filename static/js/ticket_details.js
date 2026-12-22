
const form = document.getElementById("editTicketForm");

const ticketId = form?.dataset.ticketId;
const priorityField = document.getElementById("priority");

const saveButton = document.getElementById("saveButton");

const formMessage = document.getElementById("formMessage");

const statusField = document.getElementById("status");

const notesField = document.getElementById("resolution_notes");

const deleteButton = document.getElementById(
    "confirmDeleteButton"
);

const deleteMessage = document.getElementById(
    "deleteMessage"
);


// Display response messages

function showMessage(message, type) {

    if (!formMessage) return;

    formMessage.textContent = message;

    formMessage.className = `alert alert-${type}`;

}


// Require notes for completed tickets

function updateNotesRequirement() {

    if (!saveButton || !statusField || !notesField) return;

    notesField.required = [
        "Resolved",
        "Closed"
    ].includes(statusField.value);

}

statusField?.addEventListener(
    "change",
    updateNotesRequirement
);

updateNotesRequirement();


// ==============================
// UPDATE TICKET
// ==============================

form?.addEventListener("submit", async function (event) {

    event.preventDefault();

    if (!saveButton || saveButton.disabled || !ticketId ||
        !priorityField || priorityField.disabled ||
        !statusField || statusField.disabled ||
        !notesField || notesField.readOnly) return;

    const ticketData = {

        priority: priorityField.value,

        status: statusField.value,

        resolution_notes: notesField.value.trim()

    };

    if (saveButton) saveButton.disabled = true;
    if (deleteButton) deleteButton.disabled = true;

    saveButton.textContent = "Saving changes...";

    formMessage?.classList.add("d-none");

    let saved = false;

    try {

        const response = await window.csrfFetch(
            `/api/tickets/${ticketId}`,
            {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(ticketData)
            }
        );

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.error || "Unable to update ticket"
            );

        }

        saved = true;

        showMessage(
            "Ticket updated successfully!",
            "success"
        );

        // Reload to display updated database information

        setTimeout(function () {

            window.location.reload();

        }, 1000);

    } catch (error) {

        showMessage(
            error.message || "An unexpected error occurred",
            "danger"
        );

    } finally {

        if (!saved) {

            if (saveButton) saveButton.disabled = false;
            if (deleteButton) deleteButton.disabled = false;

            saveButton.textContent = "Save Changes";

        }

    }

});


// ==============================
// DELETE TICKET
// ==============================

deleteButton?.addEventListener("click", async function () {

    if (!ticketId || deleteButton.disabled || !deleteMessage) return;

    if (deleteButton) deleteButton.disabled = true;
    if (saveButton) saveButton.disabled = true;

    deleteButton.textContent = "Deleting...";

    deleteMessage.classList.add("d-none");

    let deleted = false;

    try {

        const response = await window.csrfFetch(
            `/api/tickets/${ticketId}`,
            {
                method: "DELETE"
            }
        );

        const result = await response.json();
        if (!response.ok) {
            throw new Error(
                result.error || "Unable to delete ticket"
            );

        }

        deleted = true;

        window.location.href = "/tickets";

    } catch (error) {

        deleteMessage.textContent = error.message;

        deleteMessage.classList.remove("d-none");

    } finally {

        if (!deleted) {

            if (deleteButton) deleteButton.disabled = false;
            if (saveButton) saveButton.disabled = false;

            deleteButton.textContent = "Delete Ticket";

        }

    }

});


// ==============================
// AI TICKET ANALYSIS
// ==============================

const analyzeButton = document.getElementById(
    "analyzeButton"
);

const aiMessage = document.getElementById(
    "aiMessage"
);


analyzeButton?.addEventListener("click", async function () {

    if (!ticketId || analyzeButton.disabled || !aiMessage) return;

    const originalContent = analyzeButton.innerHTML;

    analyzeButton.disabled = true;

    analyzeButton.textContent = "Analyzing ticket...";

    aiMessage.classList.add("d-none");

    let analysisCompleted = false;

    try {

        const response = await window.csrfFetch(
            `/api/tickets/${ticketId}/analyze`,
            {
                method: "POST"
            }
        );

        const result = await response.json();
        if (!response.ok) {
            throw new Error(
                result.error || "AI analysis failed"
            );

        }

        analysisCompleted = true;

        aiMessage.textContent = result.cached
            ? "Saved AI analysis retrieved."
            : "AI analysis completed successfully!";

        aiMessage.className = "alert alert-success mt-3";

        setTimeout(function () {

            window.location.reload();

        }, 1000);

    } catch (error) {

        aiMessage.textContent = error.message;

        aiMessage.className = "alert alert-danger mt-3";

    } finally {

        if (!analysisCompleted) {

            analyzeButton.disabled = false;

            analyzeButton.innerHTML = originalContent;

        }

    }

});



// ==============================
// ACCEPT AI-SUGGESTED PRIORITY
// ==============================

const acceptPriorityButton = document.getElementById(
    "acceptPriorityButton"
);

if (acceptPriorityButton && saveButton && priorityField && !priorityField.disabled) {

    acceptPriorityButton.addEventListener("click", function () {

        const suggestedPriority =
            acceptPriorityButton.dataset.priority;

        if (priorityField.disabled || saveButton.disabled) return;

        priorityField.value = suggestedPriority;

        showMessage(
            "AI priority selected. Click Save Changes to confirm.",
            "info"
        );

        priorityField.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });

        priorityField.focus({
            preventScroll: true
        });

    });

}
