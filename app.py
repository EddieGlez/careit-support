from reference_service import get_reference_data
from flask import Flask, jsonify, request, render_template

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



app = Flask(__name__)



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

        if len(data["title"]) > 200:
            return jsonify({
                "error": "Title cannot exceed 200 characters"
            }), 400

        for field in ["application_id", "department_id"]:
            if type(data[field]) is not int or data[field] <= 0:
                return jsonify({
                    "error": f"{field} must be a positive integer"
                }), 400

        valid_priorities = [
            "Low",
            "Medium",
            "High",
            "Critical"
        ]

        priority = data.get("priority", "Medium")

        if priority not in valid_priorities:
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
def edit_ticket(ticket_id):

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "JSON data is required"
            }), 400

        valid_priorities = [
            "Low",
            "Medium",
            "High",
            "Critical"
        ]

        valid_statuses = [
            "Open",
            "In Progress",
            "Resolved",
            "Closed"
        ]

        if data.get("priority") not in valid_priorities:
            return jsonify({
                "error": "Invalid or missing priority"
            }), 400

        if data.get("status") not in valid_statuses:
            return jsonify({
                "error": "Invalid or missing status"
            }), 400

        if "resolution_notes" not in data:
            return jsonify({
                "error": "resolution_notes is required"
            }), 400

        notes = data["resolution_notes"]

        if notes is not None and not isinstance(notes, str):
            return jsonify({
                "error": "Resolution notes must be text"
            }), 400

        if isinstance(notes, str):
            data["resolution_notes"] = notes.strip()

        if data["status"] in ["Resolved", "Closed"]:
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

        if len(data["title"]) > 200:
            return jsonify({
                "error": "Title cannot exceed 200 characters"
            }), 400

        if len(data["description"]) > 3000:
            return jsonify({
                "error": "Description cannot exceed 3000 characters"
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


if __name__ == "__main__":
    app.run(debug=True, port=5001)
