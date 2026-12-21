
// ==============================
// CAREIT SUPPORT LOGIN
// ==============================

const loginForm = document.getElementById("loginForm");

const emailInput = document.getElementById("email");

const passwordInput = document.getElementById("password");

const togglePassword = document.getElementById("togglePassword");

const passwordIcon = document.getElementById("passwordIcon");

const loginButton = document.getElementById("loginButton");

const loginButtonText = document.getElementById("loginButtonText");

const loginSpinner = document.getElementById("loginSpinner");

const loginError = document.getElementById("loginError");

let isSubmitting = false;


// ==============================
// ERROR MESSAGE
// ==============================

function showError(message) {

    loginError.textContent = message;

    loginError.classList.remove("d-none");

}


function clearError() {

    loginError.textContent = "";

    loginError.classList.add("d-none");

}


// ==============================
// LOADING STATE
// ==============================

function setLoading(isLoading) {

    isSubmitting = isLoading;

    loginButton.disabled = isLoading;

    emailInput.disabled = isLoading;

    passwordInput.disabled = isLoading;

    togglePassword.disabled = isLoading;

    loginSpinner.classList.toggle(
        "d-none",
        !isLoading
    );

    loginButtonText.textContent = isLoading
        ? "Signing in..."
        : "Sign in";

}


// ==============================
// PASSWORD VISIBILITY
// ==============================

togglePassword.addEventListener("click", () => {

    const isHidden = passwordInput.type === "password";

    passwordInput.type = isHidden
        ? "text"
        : "password";

    passwordIcon.className = isHidden
        ? "bi bi-eye-slash"
        : "bi bi-eye";

    togglePassword.setAttribute(
        "aria-label",
        isHidden ? "Hide password" : "Show password"
    );

    togglePassword.setAttribute(
        "aria-pressed",
        String(isHidden)
    );

});


// ==============================
// LOGIN SUBMISSION
// ==============================

loginForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    // Prevent normal login while a demo login is in progress.

    if (loginButton.disabled) {

       return;

    }

    if (isSubmitting) return;

    clearError();

    const email = emailInput.value.trim();

    const password = passwordInput.value;

    if (!email || !password) {

        showError("Email and password are required.");

        return;

    }

    setLoading(true);

    let loginSuccessful = false;

    try {

        // Obtain a current CSRF token.

        const csrfResponse = await fetch(
            "/api/auth/csrf",
            {
                credentials: "same-origin",
                cache: "no-store"
            }
        );

        if (!csrfResponse.ok) {

            throw new Error(
                "Unable to initialize secure login."
            );

        }

        const { csrf_token } = await csrfResponse.json();

        if (!csrf_token) {

            throw new Error(
                "Missing security token."
            );

        }

        // Submit login credentials.

        const response = await fetch(
            "/api/auth/login",
            {
                method: "POST",

                credentials: "same-origin",

                headers: {

                    "Content-Type": "application/json",

                    "X-CSRFToken": csrf_token

                },

                body: JSON.stringify({

                    email,

                    password

                })
            }
        );

        if (response.status === 401) {

            showError("Invalid email or password.");

            return;

        }

        if (response.status === 400) {

            showError(
                "Unable to process login. Please try again."
            );

            return;

        }

        if (response.status === 429) {

            showError(
                "Too many login attempts. Please try again later."
            );

            return;

        }

        if (!response.ok) {

            showError(
                "Authentication service is unavailable."
            );

            return;

        }

        // Login successful.

        loginSuccessful = true;

        passwordInput.value = "";

        window.location.replace("/");

    } catch (error) {

        showError(
            "Unable to sign in. Please try again."
        );

    } finally {

        if (!loginSuccessful) {

            passwordInput.value = "";

            setLoading(false);

            passwordInput.focus();

        }

    }

});



// ==============================
// PORTFOLIO DEMO AUTHENTICATION
// ==============================

(function initializeDemoLogin() {

    const demoButton = document.getElementById(
        "demoLoginButton"
    );

    const demoSpinner = document.getElementById(
        "demoLoginSpinner"
    );

    const demoIcon = document.getElementById(
        "demoLoginIcon"
    );

    const demoButtonText = document.getElementById(
        "demoLoginButtonText"
    );

    const demoError = document.getElementById(
        "demoLoginError"
    );

    const standardLoginButton = document.getElementById(
        "loginButton"
    );

    // Demo functionality may be disabled.

    if (
        !demoButton ||
        !demoSpinner ||
        !demoIcon ||
        !demoButtonText ||
        !demoError
    ) {

        return;

    }

    let demoRequestInProgress = false;


    // ==============================
    // LOADING STATE
    // ==============================

    function setDemoLoading(isLoading) {

        demoButton.disabled = isLoading;

        if (isLoading) {

            demoSpinner.classList.remove("d-none");

            demoIcon.classList.add("d-none");

            demoButtonText.textContent =
                "Opening demo...";

        } else {

            demoSpinner.classList.add("d-none");

            demoIcon.classList.remove("d-none");

            demoButtonText.textContent =
                "Explore Live Demo";

        }

    }


    // ==============================
    // ERROR HANDLING
    // ==============================

    function showDemoError(message) {

        demoError.textContent = message;

        demoError.classList.remove("d-none");

    }


    // ==============================
    // DEMO LOGIN REQUEST
    // ==============================

    demoButton.addEventListener(
        "click",
        async function () {

            if (
                demoRequestInProgress ||
                standardLoginButton?.disabled
            ) {

                return;

            }

            demoRequestInProgress = true;

            setDemoLoading(true);

            demoError.classList.add("d-none");

            const previousLoginState =
                standardLoginButton?.disabled;

            if (standardLoginButton) {

                standardLoginButton.disabled = true;

            }

            let loginSuccessful = false;

            try {

                // Obtain a fresh CSRF token.

                const csrfResponse = await fetch(
                    "/api/auth/csrf",
                    {
                        credentials: "same-origin",
                        cache: "no-store"
                    }
                );

                if (!csrfResponse.ok) {

                    throw new Error(
                        "Unable to initialize demo access."
                    );

                }

                const csrfData =
                    await csrfResponse.json();

                if (!csrfData.csrf_token) {

                    throw new Error(
                        "Unable to validate demo access."
                    );

                }

                // Request restricted demo session.

                const response = await fetch(
                    "/api/auth/demo",
                    {

                        method: "POST",

                        credentials: "same-origin",

                        cache: "no-store",

                        headers: {

                            "X-CSRFToken":
                                csrfData.csrf_token,

                            "Accept":
                                "application/json"

                        }

                    }
                );

                const result = await response.json()
                    .catch(() => ({}));

                if (!response.ok) {

                    if (response.status === 429) {

                        throw new Error(
                            "Too many requests. "
                            + "Please try again shortly."
                        );

                    }

                    if (response.status === 409) {

                        throw new Error(
                            "An active session already "
                            + "exists. Refresh the page."
                        );

                    }

                    throw new Error(
                        result.error ||
                        "Demo access is temporarily "
                        + "unavailable."
                    );

                }

                // Verify expected demo response.

                if (
                    result.role !== "viewer" ||
                    result.is_demo !== true
                ) {

                    throw new Error(
                        "Unable to verify demo session."
                    );

                }

                loginSuccessful = true;

                // Navigate to our known local route.

                window.location.replace("/");

            } catch (error) {

                showDemoError(
                    error.message ||
                    "Unable to open the demo."
                );

            } finally {

                if (!loginSuccessful) {

                    demoRequestInProgress = false;

                    setDemoLoading(false);

                    if (standardLoginButton) {

                        standardLoginButton.disabled =
                            previousLoginState;

                    }

                }

            }

        }
    );

})();
