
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

                const response = await window.csrfFetch(
                    "/api/auth/logout",
                    {
                        method: "POST",

                        headers: {
                            "Accept": "application/json"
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
