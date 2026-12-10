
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

        const response = await fetch("/api/tickets", {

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
