from app.extensions import db
from app.models.user import User
from app.utils.validators import (
    ValidationError,
    require_fields,
    validate_email,
    validate_password,
)


def register_user(data):
    require_fields(data, ["name", "email", "password"])
    email = validate_email(data["email"])
    password = validate_password(data["password"])
    name = data["name"].strip()

    if not name:
        raise ValidationError("Name cannot be empty.", field="name")

    if User.query.filter_by(email=email).first():
        raise ValidationError("An account with this email already exists.", field="email")

    user = User(name=name, email=email, role="user")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def authenticate_user(data):
    require_fields(data, ["email", "password"])
    email = data["email"].strip().lower()
    password = data["password"]

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise ValidationError("Invalid email or password.")
    return user
