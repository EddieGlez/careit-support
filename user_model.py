
from flask_login import UserMixin


class User(UserMixin):

    def __init__(self, user_data):

        self.id = str(user_data["user_id"])

        self.full_name = user_data["full_name"]

        self.email = user_data["email"]

        self.role = user_data["role"]

        self._is_active = bool(
            user_data["is_active"]
        )

    @property
    def is_active(self):

        return self._is_active

    @property
    def is_authenticated(self):

        return self.is_active

    @property
    def is_admin(self):

        return self.role == "admin"

    @property
    def is_analyst(self):

        return self.role == "analyst"

    @property
    def is_viewer(self):

        return self.role == "viewer"
