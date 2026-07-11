import os
from dotenv import load_dotenv

# Load variables from a .env file (if present) into the environment BEFORE
# create_app() reads them via app.config.py. This is what makes DATABASE_URL,
# SECRET_KEY, etc. work just by dropping a .env file next to this script,
# instead of having to `export` them manually every time.
load_dotenv()

from app import create_app
from app.extensions import db
from app.models.user import User

app = create_app()


def _ensure_demo_admin():
    """Create a default admin account on first run so the admin dashboard is reachable."""
    if not User.query.filter_by(role="admin").first():
        admin = User(name="Admin", email="admin@optiload.dev", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)
        db.session.commit()
        app.logger.info("Created default admin account: admin@optiload.dev / Admin@123")


with app.app_context():
    db.create_all()
    _ensure_demo_admin()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=app.config.get("DEBUG", False))
