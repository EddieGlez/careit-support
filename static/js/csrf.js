
// ==============================
// CAREIT SUPPORT
// SHARED CSRF REQUEST UTILITY
// ==============================

(function initializeCsrfUtility() {

    "use strict";

    const protectedMethods = new Set([
        "POST",
        "PUT",
        "PATCH",
        "DELETE"
    ]);

    let pendingTokenRequest = null;


    // ==============================
    // RETRIEVE CSRF TOKEN
    // ==============================

    async function getCsrfToken() {

        // Share overlapping token requests.

        if (pendingTokenRequest) {

            return pendingTokenRequest;

        }

        pendingTokenRequest = (async function () {

            const response = await fetch(
                "/api/auth/csrf",
                {
                    method: "GET",
                    credentials: "same-origin",
                    cache: "no-store",
                    redirect: "error",

                    headers: {
                        "Accept": "application/json"
                    }
                }
            );

            if (!response.ok) {

                throw new Error(
                    "Unable to initialize request security."
                );

            }

            const data = await response.json();

            if (
                typeof data.csrf_token !== "string" ||
                !data.csrf_token.trim()
            ) {

                throw new Error(
                    "Unable to obtain a valid security token."
                );

            }

            return data.csrf_token;

        })();

        try {

            return await pendingTokenRequest;

        } finally {

            pendingTokenRequest = null;

        }

    }


    // ==============================
    // SECURE SAME-ORIGIN FETCH
    // ==============================

    async function csrfFetch(resource, options = {}) {

        if (
            typeof resource !== "string" &&
            !(resource instanceof URL)
        ) {

            throw new TypeError(
                "csrfFetch requires a URL or URL string."
            );

        }

        const requestUrl = new URL(
            resource,
            window.location.href
        );

        // Never send CSRF tokens to external websites.

        if (
            requestUrl.origin !== window.location.origin
        ) {

            throw new Error(
                "Cross-origin requests are not permitted."
            );

        }

        const method = String(
            options.method || "GET"
        ).toUpperCase();

        const headers = new Headers(
            options.headers || {}
        );

        // Only state-changing methods require tokens.

        if (protectedMethods.has(method)) {

            const token = await getCsrfToken();

            headers.set(
                "X-CSRFToken",
                token
            );

        }

        return fetch(

            requestUrl.href,

            {
                ...options,

                method: method,

                headers: headers,

                credentials: "same-origin",

                redirect: "error"

            }

        );

    }


    // ==============================
    // EXPOSE SHARED UTILITIES
    // ==============================

    window.getCsrfToken = getCsrfToken;

    window.csrfFetch = csrfFetch;

})();
