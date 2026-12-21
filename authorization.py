
from functools import wraps

from flask import (
    jsonify,
    request,
    abort
)

from flask_login import (
    current_user,
    login_required
)


# ==============================
# ROLE PERMISSIONS
# ==============================

ROLE_PERMISSIONS = {

    "admin": frozenset({

        "tickets.view",
        "tickets.create",
        "tickets.update",
        "tickets.delete",
        "analytics.view",
        "reports.download",
        "ai.generate"

    }),

    "analyst": frozenset({

        "tickets.view",
        "tickets.create",
        "tickets.update",
        "analytics.view",
        "reports.download",
        "ai.generate"

    }),

    "viewer": frozenset({

        "tickets.view",
        "analytics.view",
        "reports.download"

    })

}


# ==============================
# CHECK ROLE PERMISSION
# ==============================

def has_permission(role, permission):

    if not isinstance(role, str):

        return False

    if not isinstance(permission, str):

        return False

    permissions = ROLE_PERMISSIONS.get(
        role,
        frozenset()
    )

    return permission in permissions


# ==============================
# CURRENT USER PERMISSION
# ==============================

def current_user_has_permission(permission):

    if not current_user.is_authenticated:

        return False

    if not current_user.is_active:

        return False

    return has_permission(
        current_user.role,
        permission
    )


# ==============================
# PERMISSION DECORATOR
# ==============================

def permission_required(permission):

    def decorator(view_function):

        @wraps(view_function)
        @login_required
        def wrapped_view(*args, **kwargs):

            if not current_user_has_permission(
                permission
            ):

                if request.path.startswith("/api/"):

                    return jsonify({

                        "error": "Permission denied"

                    }), 403

                abort(403)

            return view_function(
                *args,
                **kwargs
            )

        return wrapped_view

    return decorator
