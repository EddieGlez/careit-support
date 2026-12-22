from functools import wraps
from threading import Lock
from flask import redirect, url_for
from ai_insights_service import (
    generate_operational_insights
)

from analytics_api import get_dashboard_analytics

from openai import (
    APIError,
    APITimeoutError,
    RateLimitError
)

from analytics_api import (
    get_prepared_dataset,
    get_filter_options,
    ANALYTICS_HANDLERS
)

from report_service import generate_report_csv
from reference_service import get_reference_data
from flask import Flask, jsonify, request, render_template, Response

import mysql.connector

from database import connect_database
from analytics import get_dashboard_stats

from ai_service import analyze_ticket
from openai import OpenAIError

from ticket_service import (
    get_all_tickets,
    get_ticket_by_id,
    create_ticket,
    update_ticket,
    delete_ticket,
    save_ai_analysis
)

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from werkzeug.exceptions import (
    RequestEntityTooLarge,
    TooManyRequests
)


import os

from dotenv import load_dotenv
from datetime import timedelta

from flask import session

from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)

from flask_wtf.csrf import (
    CSRFProtect,
    CSRFError,
    generate_csrf
)

from auth_service import (
    authenticate_user,
    get_user_by_id
)

from authorization import (
    permission_required,
    current_user_has_permission
)

from user_model import User

from demo_service import (
    is_demo_enabled,
    get_demo_user,
    create_demo_expiration,
    is_valid_demo_session,
    is_reserved_demo_account
)

load_dotenv()
app = Flask(__name__)

app.jinja_env.globals["has_permission"] = (
    current_user_has_permission
)

app.jinja_env.globals["is_demo_enabled"] = (
    is_demo_enabled
)

# Prevent simultaneous operational AI requests
operational_insights_lock = Lock()



# ==============================
# AUTHENTICATION CONFIGURATION
# ==============================

secret_key = os.getenv("SECRET_KEY")

if (
    not secret_key
    or len(secret_key) < 32
    or secret_key == "replace_with_a_random_secret_key"
):

    raise RuntimeError(
        "A secure SECRET_KEY must be configured."
    )


app.config.update(

    SECRET_KEY=secret_key,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=(
        os.getenv(
            "SESSION_COOKIE_SECURE",
            "true"
        ).lower() == "true"
    ),
    PERMANENT_SESSION_LIFETIME=timedelta(
        minutes=30
    ),

        SESSION_REFRESH_EACH_REQUEST=False,

    WTF_CSRF_ENABLED=True,
    WTF_CSRF_CHECK_DEFAULT=True,
    WTF_CSRF_METHODS={
        "POST",
        "PUT",
        "PATCH",
        "DELETE"
    },

    WTF_CSRF_HEADERS=[
        "X-CSRFToken",
        "X-CSRF-Token"
    ],

    WTF_CSRF_TIME_LIMIT=1800,

    WTF_CSRF_SSL_STRICT=True

)


# ==============================
# PRODUCTION SECURITY
# ==============================

APP_ENV = os.getenv(
    "APP_ENV",
    "development"
).strip().lower()

if APP_ENV not in {
    "development",
    "production"
}:
    raise RuntimeError("Invalid APP_ENV configuration.")

IS_PRODUCTION = APP_ENV == "production"

app.config.update(

    MAX_CONTENT_LENGTH=64 * 1024,

    AI_GENERATION_ENABLED=(
        not IS_PRODUCTION
        and os.getenv(
            "AI_GENERATION_ENABLED",
            "true"
        ).strip().lower() == "true"
    ),

    RATE_LIMIT_STORAGE_URI=os.getenv(
        "RATE_LIMIT_STORAGE_URI",
        "memory://"
    )

)

if IS_PRODUCTION:

    app.config["DEBUG"] = False

    app.config["SESSION_COOKIE_SECURE"] = True

    app.config["TRUSTED_HOSTS"] = [
        "careit.eddiegonzalez.me"
    ]

    if not app.config[
        "RATE_LIMIT_STORAGE_URI"
    ].startswith(("redis://", "rediss://")):

        raise RuntimeError(
            "Production requires Redis-backed "
            "rate limiting."
        )


# Initialize Flask-Login

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.session_protection = "strong"


# Create CSRF extension without registering
# the request hook yet.

csrf = CSRFProtect()


# ==============================
# REQUEST RATE LIMITING
# ==============================

limiter = Limiter(

    key_func=get_remote_address,

    application_limits=[
        "300 per minute"
    ],

    storage_uri=app.config[
        "RATE_LIMIT_STORAGE_URI"
    ],

    strategy="moving-window",

    headers_enabled=True,

    enabled=IS_PRODUCTION,

    swallow_errors=False

)

limiter.init_app(app)


# ==============================
# AUTHENTICATED USER LOADER
# ==============================

@login_manager.user_loader
def load_user(user_id):

    try:

        user_id = int(user_id)

    except (ValueError, TypeError):

        return None

    user_data = get_user_by_id(user_id)

    if user_data is None:

        return None

    if not user_data["is_active"]:

        return None

    # Reserved demo accounts require a valid demo session.

    if is_reserved_demo_account(user_data["user_id"]):

        if session.get("is_demo") is not True:

            return None


    # Validate restricted demo sessions

    if session.get("is_demo"):

       if not is_valid_demo_session(

            user_data["user_id"],

            user_data["role"],

            session.get("demo_expires_at")

       ):

            return None

    return User(user_data)



@login_manager.unauthorized_handler
def unauthorized():

    if request.path.startswith("/api/"):

        response = jsonify({
            "error": "Authentication required"
        })

        response.headers["Cache-Control"] = "no-store"

        return response, 401

    return redirect(
        url_for("login_page")
    )


# ==============================
# PUBLIC APPLICATION ENDPOINTS
# ==============================

PUBLIC_ENDPOINTS = frozenset({
    "static",
    "login_page",
    "auth_login",
    "auth_csrf_token",
    "auth_demo_login"
})


# ==============================
# GLOBAL AUTHENTICATION CHECK
# ==============================

@app.before_request
def require_authentication():

    if request.endpoint is None:

        return None

    if request.endpoint in PUBLIC_ENDPOINTS:

        return None

    if not current_user.is_authenticated:

        return login_manager.unauthorized()

    return None


# ==============================
# CENTRAL CSRF ENFORCEMENT
# ==============================

# Register CSRF protection after the authentication
# guard to preserve HTTP 401 responses for
# unauthenticated protected requests.

csrf.init_app(app)


# ==============================
# CENTRAL CSRF ERROR HANDLER
# ==============================

@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    """
    Return a consistent security response when
    CSRF token validation fails.
    """

    message = (
        "Invalid or missing security token. "
        "Please refresh the page and try again."
    )

    if request.path.startswith("/api/"):

        response = jsonify({
            "error": message,
            "code": "csrf_failed"
        })

        response.status_code = 400

    else:

        response = app.response_class(
            response=message,
            status=400,
            mimetype="text/plain"
        )

    response.headers["Cache-Control"] = "no-store"

    return response


# ==============================
# AI GENERATION PROTECTION
# ==============================

def ai_generation_required(view_function):

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):

        if (
            IS_PRODUCTION
            or not app.config.get(
                "AI_GENERATION_ENABLED",
                False
            )
        ):

            return jsonify({

                "error": (
                    "New AI generation is disabled "
                    "in this portfolio environment."
                ),

                "code": "ai_generation_disabled"

            }), 403

        return view_function(*args, **kwargs)

    return wrapped_view


@app.context_processor
def inject_ai_configuration():

    return {
        "ai_generation_enabled": (
            not IS_PRODUCTION
            and app.config.get(
                "AI_GENERATION_ENABLED",
                False
            )
        )
    }


# ==============================
# PROTECTED RESPONSE CACHING
# ==============================

@app.after_request
def prevent_protected_response_caching(response):

    if (
        request.endpoint is not None
        and request.endpoint != "static"
    ):

        response.headers["Cache-Control"] = (
            "no-store"
        )

    return response


# ==============================
# HTTP SECURITY HEADERS
# ==============================

@app.after_request
def apply_security_headers(response):

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    response.headers["X-Frame-Options"] = (
        "DENY"
    )

    response.headers["Referrer-Policy"] = (
        "strict-origin-when-cross-origin"
    )

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    if IS_PRODUCTION:

        response.headers[
            "Strict-Transport-Security"
        ] = "max-age=31536000"

    return response


# ==============================
# REQUEST SIZE ERROR HANDLER
# ==============================

@app.errorhandler(RequestEntityTooLarge)
def handle_request_too_large(error):

    response = jsonify({

        "error": "Request exceeds the allowed size.",

        "code": "request_too_large"

    })

    response.status_code = 413

    response.headers["Cache-Control"] = (
        "no-store"
    )

    return response


# ==============================
# RATE LIMIT ERROR HANDLER
# ==============================

@app.errorhandler(TooManyRequests)
def handle_rate_limit(error):

    response = jsonify({

        "error": (
            "Too many requests. "
            "Please try again later."
        ),

        "code": "rate_limit_exceeded"

    })

    response.status_code = 429

    response.headers["Cache-Control"] = (
        "no-store"
    )

    return response


# ==============================
# LOGIN PAGE
# ==============================

@app.route("/login", methods=["GET"])
def login_page():

    if current_user.is_authenticated:

        return redirect(
            url_for("home")
        )

    response = app.make_response(
        render_template("login.html")
    )

    response.headers["Cache-Control"] = "no-store"

    return response


# ==============================
# CSRF TOKEN
# ==============================

@app.route(
    "/api/auth/csrf",
    methods=["GET"]
)
@limiter.limit("60 per minute")
def auth_csrf_token():

    response = jsonify({
        "csrf_token": generate_csrf()
    })

    response.headers["Cache-Control"] = (
        "no-store"
    )

    return response, 200


# ==============================
# USER LOGIN
# ==============================

@app.route(
    "/api/auth/login",
    methods=["POST"]
)
@limiter.limit("5 per minute; 20 per hour")
def auth_login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({

            "error": "JSON data is required"

        }), 400

    email = data.get("email")

    password = data.get("password")

    if (
        not isinstance(email, str)
        or not isinstance(password, str)
        or not email.strip()
        or not password
    ):

        return jsonify({

            "error": "Email and password are required"

        }), 400

    try:

        user_data = authenticate_user(
            email,
            password
        )

        if user_data is None:

            return jsonify({

                "error": "Invalid email or password"

            }), 401

        # Prevent password login for the reserved demo account.

        if is_reserved_demo_account(user_data["user_id"]):

            return jsonify({

                "error": "Invalid email or password"

            }), 401


        # Clear the previous session

        session.clear()

        user = User(user_data)

        if not login_user(
            user,
            remember=False,
            fresh=True
        ):

            return jsonify({

                "error": "Invalid email or password"

            }), 401

        session.permanent = True

        response = jsonify({

            "message": "Login successful",

            "user": {
                "user_id": int(user.id),
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role
            }

        })

        response.headers["Cache-Control"] = (
            "no-store"
        )

        return response, 200

    except mysql.connector.Error:

        app.logger.exception(
            "Database error during authentication"
        )

        return jsonify({

            "error": (
                "Authentication service unavailable"
            )

        }), 503


# ==============================
# PORTFOLIO DEMO LOGIN
# ==============================

@app.route(
    "/api/auth/demo",
    methods=["POST"]
)
@limiter.limit("10 per minute")
def auth_demo_login():

    # Do not replace an existing authenticated session

    if current_user.is_authenticated:

        return jsonify({

            "error":
                "An authenticated session already exists."

        }), 409

    # Verify demo access is enabled

    if not is_demo_enabled():

        return jsonify({

            "error": "Demo access is unavailable."

        }), 404

    try:

        # Retrieve the server-configured viewer account

        user_data = get_demo_user()

        if user_data is None:

            return jsonify({

                "error":
                    "Demo access is temporarily unavailable."

            }), 503

        # Establish a new restricted session

        session.clear()

        user = User(user_data)

        if not login_user(
            user,
            remember=False,
            fresh=True
        ):

            session.clear()

            return jsonify({

                "error":
                    "Unable to establish demo session."

            }), 503

        session.permanent = True

        session["is_demo"] = True

        session["demo_expires_at"] = (
            create_demo_expiration()
        )

        response = jsonify({

            "message":
                "Demo session established successfully.",

            "role": "viewer",

            "is_demo": True,

            "redirect": url_for("home")

        })

        response.headers["Cache-Control"] = (
            "no-store"
        )

        return response, 200

    except mysql.connector.Error:

        session.clear()

        return jsonify({

            "error":
                "Demo access is temporarily unavailable."

        }), 503


# ==============================
# USER LOGOUT
# ==============================

@app.route(
    "/api/auth/logout",
    methods=["POST"]
)
@login_required
def auth_logout():

    logout_user()

    session.clear()

    response = jsonify({

        "message": "Logout successful"

    })

    response.headers["Cache-Control"] = (
        "no-store"
    )

    return response, 200


# ==============================
# CURRENT AUTHENTICATED USER
# ==============================

@app.route(
    "/api/auth/me",
    methods=["GET"]
)
@login_required
def auth_current_user():

    response = jsonify({

        "user_id": int(current_user.id),

        "full_name": current_user.full_name,

        "email": current_user.email,

        "role": current_user.role

    })

    response.headers["Cache-Control"] = (
        "no-store"
    )

    return response, 200

# ==============================
# APPLICATION VALIDATION RULES
# ==============================

VALID_PRIORITIES = (
    "Low",
    "Medium",
    "High",
    "Critical"
)

VALID_STATUSES = (
    "Open",
    "In Progress",
    "Resolved",
    "Closed"
)

COMPLETED_STATUSES = (
    "Resolved",
    "Closed"
)

MAX_TITLE_LENGTH = 200

MAX_DESCRIPTION_LENGTH = 5000

MAX_RESOLUTION_NOTES_LENGTH = 5000

MAX_AI_DESCRIPTION_LENGTH = 3000


@app.route("/")
def home():

    try:

        stats = get_dashboard_stats()

        return render_template(
            "dashboard.html",
            stats=stats
        )

    except mysql.connector.Error:

        app.logger.exception(
            "Failed to load dashboard"
        )

        return "Unable to load dashboard", 500



@app.route("/api/health")
def health_check():

    connection = None
    cursor = None

    try:
        connection = connect_database()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT COUNT(*) AS total FROM tickets"
        )

        result = cursor.fetchone()

        return jsonify({
            "application": "CareIT Support",
            "status": "online",
            "database": "connected",
            "total_tickets": result["total"]
        })

    except mysql.connector.Error:
        app.logger.exception("Database health check failed")

        return jsonify({
            "application": "CareIT Support",
            "status": "error",
            "database": "disconnected"
        }), 503

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()



@app.route("/api/tickets", methods=["GET"])
def list_tickets():

    try:
        status = request.args.get("status")
        priority = request.args.get("priority")
        search = request.args.get("search")

        tickets = get_all_tickets(
            status=status,
            priority=priority,
            search=search
        )

        return jsonify({
            "total": len(tickets),
            "tickets": tickets
        }), 200

    except mysql.connector.Error:
        app.logger.exception("Failed to retrieve tickets")

        return jsonify({
            "error": "Unable to retrieve tickets"
        }), 500


@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def ticket_details(ticket_id):

    try:
        ticket = get_ticket_by_id(ticket_id)

        if ticket is None:
            return jsonify({
                "error": "Ticket not found"
            }), 404

        return jsonify(ticket), 200

    except mysql.connector.Error:
        app.logger.exception("Failed to retrieve ticket")

        return jsonify({
            "error": "Unable to retrieve ticket"
        }), 500


@app.route("/api/tickets", methods=["POST"])
@permission_required("tickets.create")
def add_ticket():

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "JSON data is required"
            }), 400

        required_fields = [
            "application_id",
            "department_id",
            "title",
            "description"
        ]

        for field in required_fields:
            if field not in data:
                return jsonify({
                    "error": f"{field} is required"
                }), 400

        for field in ["title", "description"]:
            if (
                not isinstance(data[field], str)
                or not data[field].strip()
            ):
                return jsonify({
                    "error": f"{field} must contain text"
                }), 400

            data[field] = data[field].strip()


        if len(data["title"]) > MAX_TITLE_LENGTH:
            return jsonify({
                "error": (
                    f"Title cannot exceed "
                    f"{MAX_TITLE_LENGTH} characters"
                )
            }), 400

        if len(data["description"]) > MAX_DESCRIPTION_LENGTH:
            return jsonify({
                "error": (
                    f"Description cannot exceed "
                    f"{MAX_DESCRIPTION_LENGTH} characters"
                )
            }), 400


        for field in ["application_id", "department_id"]:
            if type(data[field]) is not int or data[field] <= 0:
                return jsonify({
                    "error": f"{field} must be a positive integer"
                }), 400


        priority = data.get("priority", "Medium")

        if priority not in VALID_PRIORITIES:
            return jsonify({
                "error": "Invalid priority"
            }), 400

        ticket_id = create_ticket(data)

        return jsonify({
            "message": "Ticket created successfully",
            "ticket_id": ticket_id
        }), 201

    except mysql.connector.Error as error:

        if error.errno == 1452:
            return jsonify({
                "error": "Invalid application or department ID"
            }), 400

        app.logger.exception("Failed to create ticket")

        return jsonify({
            "error": "Unable to create ticket"
        }), 500

@app.route("/api/tickets/<int:ticket_id>", methods=["PUT"])
@permission_required("tickets.update")
def edit_ticket(ticket_id):

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "JSON data is required"
            }), 400

        if data.get("priority") not in VALID_PRIORITIES:
            return jsonify({
                "error": "Invalid or missing priority"
            }), 400

        if data.get("status") not in VALID_STATUSES:
            return jsonify({
                "error": "Invalid or missing status"
            }), 400

        if "resolution_notes" not in data:
            return jsonify({
                "error": "resolution_notes is required"
            }), 400

        notes = data["resolution_notes"]

        if not isinstance(notes, str):
            return jsonify({
                "error": "Resolution notes must be text"
            }), 400

        data["resolution_notes"] = notes.strip()

        if len(data["resolution_notes"]) > MAX_RESOLUTION_NOTES_LENGTH:
            return jsonify({
                "error": (
                    f"Resolution notes cannot exceed "
                    f"{MAX_RESOLUTION_NOTES_LENGTH} characters"
                )
            }), 400

        if data["status"] in COMPLETED_STATUSES:
            if not data["resolution_notes"]:
                return jsonify({
                    "error": "Resolution notes are required"
                }), 400

        updated = update_ticket(ticket_id, data)

        if not updated:
            return jsonify({
                "error": "Ticket not found"
            }), 404

        return jsonify({
            "message": "Ticket updated successfully",
            "ticket_id": ticket_id
        }), 200

    except mysql.connector.Error:
        app.logger.exception("Failed to update ticket")

        return jsonify({
            "error": "Unable to update ticket"
        }), 500


@app.route("/api/tickets/<int:ticket_id>", methods=["DELETE"])
@permission_required("tickets.delete")
def remove_ticket(ticket_id):

    try:
        deleted = delete_ticket(ticket_id)

        if not deleted:
            return jsonify({
                "error": "Ticket not found"
            }), 404

        return jsonify({
            "message": "Ticket deleted successfully",
            "ticket_id": ticket_id
        }), 200

    except mysql.connector.Error:

        app.logger.exception("Failed to delete ticket")

        return jsonify({
            "error": "Unable to delete ticket"
        }), 500



@app.route("/tickets")
def tickets_page():

    try:
        status = request.args.get("status")
        priority = request.args.get("priority")
        search = request.args.get("search")

        tickets = get_all_tickets(
            status=status,
            priority=priority,
            search=search
        )

        return render_template(
            "tickets.html",
            tickets=tickets
        )

    except mysql.connector.Error:

        app.logger.exception(
            "Failed to load tickets page"
        )

        return "Unable to load tickets", 500

@app.route("/tickets/new")
@permission_required("tickets.create")
def new_ticket_page():

    try:
        reference_data = get_reference_data()

        return render_template(
            "create_ticket.html",
            applications=reference_data["applications"],
            departments=reference_data["departments"]
        )

    except mysql.connector.Error:

        app.logger.exception(
            "Failed to load ticket creation page"
        )

        return "Unable to load ticket form", 500


@app.route("/tickets/<int:ticket_id>")
def ticket_details_page(ticket_id):

    try:
        ticket = get_ticket_by_id(ticket_id)

        if ticket is None:
            return "Ticket not found", 404

        return render_template(
            "ticket_details.html",
            ticket=ticket
        )

    except mysql.connector.Error:

        app.logger.exception(
            "Failed to load ticket details page"
        )

        return "Unable to load ticket details", 500


@app.route(
    "/api/tickets/<int:ticket_id>/analyze",
    methods=["POST"]
)
@permission_required("ai.generate")
@ai_generation_required
def analyze_ticket_endpoint(ticket_id):

    try:

        # Retrieve the existing ticket

        ticket = get_ticket_by_id(ticket_id)

        if ticket is None:

            return jsonify({
                "error": "Ticket not found"
            }), 404

        # Reuse existing AI analysis

        if (
            ticket["ai_category"]
            and ticket["ai_suggested_priority"]
            and ticket["ai_recommendations"]
        ):

            return jsonify({
                "message": "Existing AI analysis retrieved",
                "ticket_id": ticket_id,
                "cached": True,
                "category": ticket["ai_category"],
                "suggested_priority":
                    ticket["ai_suggested_priority"],
                "recommendations":
                    ticket["ai_recommendations"]
            }), 200

        # Generate a new AI analysis

        analysis = analyze_ticket(
            title=ticket["title"],
            description=ticket["description"],
            application=ticket["application"],
            department=ticket["department"]
        )

        # Save AI results in MySQL

        saved = save_ai_analysis(
            ticket_id,
            analysis
        )

        if not saved:

            return jsonify({
                "error": "Unable to save AI analysis"
            }), 409

        return jsonify({
            "message": "AI analysis completed successfully",
            "ticket_id": ticket_id,
            "cached": False,
            "analysis": analysis
        }), 200

    except OpenAIError as error:

        app.logger.warning(
            "AI service failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": (
                "AI service is currently unavailable. "
                "Please check your API configuration."
            )
        }), 503

    except mysql.connector.Error:

        app.logger.exception(
            "Database error during AI analysis"
        )

        return jsonify({
            "error": "Unable to process AI analysis"
        }), 500

    except Exception as error:

        app.logger.warning(
            "AI analysis failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": "Unable to generate AI recommendations"
        }), 500

@app.route("/api/ai/analyze", methods=["POST"])
@permission_required("ai.generate")
@ai_generation_required
def analyze_new_ticket():

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "JSON data is required"
            }), 400

        # Validate the title and description

        for field in ["title", "description"]:

            value = data.get(field)

            if not isinstance(value, str) or not value.strip():
                return jsonify({
                    "error": f"{field} is required"
                }), 400

            data[field] = value.strip()

        # Limit input length to control API usage

        if len(data["title"]) > MAX_TITLE_LENGTH:
            return jsonify({
                "error": (
                    f"Title cannot exceed "
                    f"{MAX_TITLE_LENGTH} characters"
                )
            }), 400

        if len(data["description"]) > MAX_AI_DESCRIPTION_LENGTH:
            return jsonify({
                "error": (
                    f"Description cannot exceed "
                    f"{MAX_AI_DESCRIPTION_LENGTH} characters"
                )
            }), 400

        # Validate application and department IDs

        for field in ["application_id", "department_id"]:

            if type(data.get(field)) is not int or data[field] <= 0:
                return jsonify({
                    "error": f"Invalid {field}"
                }), 400

        reference_data = get_reference_data()

        application = next(
            (
                item["name"]
                for item in reference_data["applications"]
                if item["application_id"] == data["application_id"]
            ),
            None
        )

        department = next(
            (
                item["name"]
                for item in reference_data["departments"]
                if item["department_id"] == data["department_id"]
            ),
            None
        )

        if not application or not department:
            return jsonify({
                "error": "Invalid application or department"
            }), 400

        # Generate AI recommendations

        analysis = analyze_ticket(
            title=data["title"],
            description=data["description"],
            application=application,
            department=department
        )

        return jsonify({
            "message": "AI analysis completed",
            "analysis": analysis
        }), 200

    except OpenAIError as error:

        app.logger.warning(
            "AI preview failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": "AI service is currently unavailable"
        }), 503

    except mysql.connector.Error:

        app.logger.exception(
            "Unable to retrieve reference data"
        )

        return jsonify({
            "error": "Database service unavailable"
        }), 500

    except Exception as error:

        app.logger.warning(
            "AI preview failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": "Unable to analyze ticket"
        }), 500



def get_analytics_filters():

    filters = {

        "date_range": request.args.get(
            "date_range", "all"
        ).strip(),

        "application": request.args.get(
            "application", ""
        ).strip(),

        "department": request.args.get(
            "department", ""
        ).strip(),

        "priority": request.args.get(
            "priority", ""
        ).strip(),

        "status": request.args.get(
            "status", ""
        ).strip()

    }

    # Validate date range
    allowed_ranges = {
        "all", "30", "90", "180", "year"
    }

    if filters["date_range"] not in allowed_ranges:

        raise ValueError("Invalid date range")


    # Validate priority
    allowed_priorities = {
        "", "Critical", "High", "Medium", "Low"
    }

    if filters["priority"] not in allowed_priorities:

        raise ValueError("Invalid priority")


    # Validate ticket status
    allowed_statuses = {
        "", "Open", "In Progress", "Resolved", "Closed"
    }

    if filters["status"] not in allowed_statuses:

        raise ValueError("Invalid status")


    # Restrict excessive input lengths
    for field in ["application", "department"]:

        if len(filters[field]) > 255:

            raise ValueError(
                f"Invalid {field} filter"
            )

    return filters



@app.route(
    "/api/analytics/<string:section>",
    methods=["GET"]
)
def analytics_endpoint(section):

    handler = ANALYTICS_HANDLERS.get(section)

    if handler is None:

        return jsonify({
            "error": "Analytics section not found"
        }), 404


    # Validate filter parameters

    try:

        filters = get_analytics_filters()

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400


    # Generate the filtered analytics

    try:

        df = get_prepared_dataset(filters)

        result = handler(df)

        response = jsonify(result)

        response.headers["Cache-Control"] = "no-store"

        return response, 200

    except mysql.connector.Error:

        app.logger.exception(
            "Database error during analytics request"
        )

        return jsonify({
            "error": "Unable to retrieve analytics data"
        }), 500

    except Exception:

        app.logger.exception(
            "Analytics processing failed"
        )

        return jsonify({
            "error": "Unable to generate analytics"
        }), 500


@app.route("/api/analytics/filters", methods=["GET"])
def analytics_filter_options():

    try:

        options = get_filter_options()

        response = jsonify(options)

        response.headers["Cache-Control"] = "no-store"

        return response, 200

    except Exception:

        app.logger.exception(
            "Unable to retrieve analytics filter options"
        )

        return jsonify({
            "error": "Unable to retrieve filter options"
        }), 500



@app.route(
    "/api/reports/<string:report_name>/csv",
    methods=["GET"]
)
def download_csv_report(report_name):

    allowed_reports = {

        "operational_summary",

        "sla_summary",

        "application_performance",

        "department_performance",

        "monthly_trends",

        "overdue_tickets",

        "incident_matrix",

        "priority_distribution"

    }

    # Validate the requested report

    if report_name not in allowed_reports:

        return jsonify({
            "error": "Report not found"
        }), 404

    try:

        csv_content = generate_report_csv(
            report_name
        )

        filename = f"{report_name}.csv"

        return Response(

            csv_content,

            content_type="text/csv; charset=utf-8",

            headers={

                "Content-Disposition":
                    f'attachment; filename="{filename}"',

                "Cache-Control":
                    "no-store",

                "X-Content-Type-Options":
                    "nosniff"

            }

        )

    except mysql.connector.Error:

        app.logger.exception(
            "Database error during CSV export"
        )

        return jsonify({
            "error": "Unable to retrieve report data"
        }), 500

    except Exception:

        app.logger.exception(
            "CSV report generation failed"
        )

        return jsonify({
            "error": "Unable to generate CSV report"
        }), 500


@app.route("/reports")
def reports_page():

    reports = [

        {
            "name": "operational_summary",
            "title": "Operational Summary",
            "description": (
                "Overall ticket volume, resolution "
                "rates, average resolution time "
                "and AI adoption statistics."
            )
        },

        {
            "name": "sla_summary",
            "title": "SLA Compliance",
            "description": (
                "Service level compliance, breached "
                "targets and overdue incidents."
            )
        },

        {
            "name": "application_performance",
            "title": "Application Performance",
            "description": (
                "Incident volume, resolution time "
                "and SLA performance by application."
            )
        },

        {
            "name": "department_performance",
            "title": "Department Performance",
            "description": (
                "Operational performance and "
                "incident statistics by department."
            )
        },

        {
            "name": "monthly_trends",
            "title": "Monthly Trends",
            "description": (
                "Historical ticket activity, "
                "resolution trends and estimated backlog."
            )
        },

        {
            "name": "overdue_tickets",
            "title": "Overdue Tickets",
            "description": (
                "Unresolved incidents that have "
                "exceeded their SLA resolution targets."
            )
        },

        {
            "name": "incident_matrix",
            "title": "Incident Matrix",
            "description": (
                "Cross-tabulated incidents by "
                "application and department."
            )
        },

        {
            "name": "priority_distribution",
            "title": "Priority Distribution",
            "description": (
                "Breakdown of incidents by "
                "assigned priority level."
            )
        }

    ]

    return render_template(
        "reports.html",
        reports=reports
    )

@app.route("/analytics")
def analytics_page():

    return render_template("analytics.html")


# ==============================
# AI OPERATIONAL INSIGHTS
# ==============================

@app.route(
    "/api/analytics/insights",
    methods=["POST"]
)
@permission_required("ai.generate")
@ai_generation_required
def operational_insights_endpoint():

    # Validate dashboard filters

    try:

        filters = get_analytics_filters()

    except ValueError as error:

        return jsonify({

            "error": str(error)

        }), 400


    # Prevent overlapping AI requests

    if not operational_insights_lock.acquire(
        blocking=False
    ):

        return jsonify({

            "error": (

                "Operational insights are already "

                "being generated. Try again shortly."

            )

        }), 409


    try:

        # Retrieve filtered analytics

        df = get_prepared_dataset(filters)


        # Do not call OpenAI for empty results

        if df.empty:

            return jsonify({

                "error": (

                    "No tickets match the selected "

                    "dashboard filters."

                )

            }), 400


        # Calculate analytical statistics

        dashboard_data = get_dashboard_analytics(
            df
        )


        # Generate structured AI insights

        result = generate_operational_insights(

            dashboard_data,

            filters

        )


        # Include analytical context in response

        response = jsonify({

            "insights": result["insights"],

            "model": result["model"],

            "filters": filters,

            "total_tickets": dashboard_data[
                "summary"
            ]["total_tickets"]

        })

        response.headers["Cache-Control"] = "no-store"

        return response, 200


    except RateLimitError:

        return jsonify({

            "error": (

                "The AI service rate limit or "

                "available quota has been reached."

            )

        }), 429


    except APITimeoutError:

        return jsonify({

            "error": (

                "The AI service request timed out."

            )

        }), 504


    except APIError:

        app.logger.exception(
            "OpenAI operational insights request failed"
        )

        return jsonify({

            "error": (

                "The AI service is currently unavailable."

            )

        }), 502


    except Exception:

        app.logger.exception(
            "Operational insights generation failed"
        )

        return jsonify({

            "error": (

                "Unable to generate operational insights."

            )

        }), 500


    finally:

        operational_insights_lock.release()



# ==============================
# APPLICATION STARTUP
# ==============================

if __name__ == "__main__":

    if IS_PRODUCTION:

        raise RuntimeError(
            "Use a production WSGI server."
        )

    app.run(
        host="127.0.0.1",
        debug=True,
        port=5001
    )
