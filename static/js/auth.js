
// ==============================
// CAREIT SUPPORT SESSION CONTROL
// ==============================

const logoutButton = document.getElementById(
    "logoutButton"
);

const logoutError = document.getElementById(
    "logoutError"
);

if (logoutButton) {

    logoutButton.addEventListener(
        "click",
        async () => {

            logoutButton.disabled = true;

            logoutError.classList.add("d-none");

            try {

                const csrfResponse = await fetch(
                    "/api/auth/csrf",
                    {
                        credentials: "same-origin",
                        cache: "no-store"
                    }
                );

                if (!csrfResponse.ok) {

                    throw new Error(
                        "Unable to obtain security token."
                    );

                }

                const { csrf_token } =
                    await csrfResponse.json();

                if (!csrf_token) {

                    throw new Error(
                        "Missing security token."
                    );

                }

                const response = await fetch(
                    "/api/auth/logout",
                    {
                        method: "POST",

                        credentials: "same-origin",

                        headers: {
                            "X-CSRFToken": csrf_token
                        }
                    }
                );

                if (
                    response.ok
                    || response.status === 401
                ) {

                    window.location.replace(
                        "/login"
                    );

                    return;

                }

                throw new Error("Logout failed.");

            } catch (error) {

                logoutError.textContent =
                    "Unable to sign out. Please try again.";

                logoutError.classList.remove(
                    "d-none"
                );

                logoutButton.disabled = false;

            }

        }
    );

}
