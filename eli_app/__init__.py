"""ELI Institute placement-test application package."""

from .core import app, init_db, reset_admin_password_from_terminal

# Import route modules to register their views on the shared Flask app.
from . import public_routes  # noqa: F401
from . import course_routes  # noqa: F401
from . import test_routes  # noqa: F401
from . import admin_auth_routes  # noqa: F401
from . import admin_routes  # noqa: F401

# Initialize or migrate the existing database after all routes are registered.
init_db()

__all__ = ["app", "init_db", "reset_admin_password_from_terminal"]
