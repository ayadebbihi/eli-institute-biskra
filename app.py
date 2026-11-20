"""Run the ELI Institute placement-test web application.

For development and local use, run ``python app.py`` from this directory.
"""

import sys
from eli_app import app, reset_admin_password_from_terminal


if __name__ == "__main__":
    if "--reset-admin-password" in sys.argv:
        reset_admin_password_from_terminal()
        raise SystemExit(0)

    print("Eli Institute Placement Test is starting...")
    print("On this computer: http://127.0.0.1:5000")
    print("Initial admin setup (first run): http://127.0.0.1:5000/admin/setup")
    print("Admin login: http://127.0.0.1:5000/admin/login")
    print("Short admin link: http://127.0.0.1:5000/admin-access")
    print("Admin dashboard: http://127.0.0.1:5000/admin")
    print("For LAN access, use this computer's IPv4 address on a trusted network.")
    print("Do not expose port 5000 directly to the public internet.")
    app.run(host="0.0.0.0", port=5000, debug=False)
