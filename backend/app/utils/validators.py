import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(Exception):
    def __init__(self, message, field=None):
        super().__init__(message)
        self.message = message
        self.field = field


def require_fields(data, fields):
    missing = [f for f in fields if data.get(f) in (None, "")]
    if missing:
        raise ValidationError(f"Missing required field(s): {', '.join(missing)}")


def validate_email(email):
    if not email or not EMAIL_RE.match(email):
        raise ValidationError("Please enter a valid email address.", field="email")
    return email.strip().lower()


def validate_password(password):
    if not password or len(password) < 6:
        raise ValidationError(
            "Password must be at least 6 characters long.", field="password"
        )
    return password


def validate_positive_number(value, field_name):
    try:
        num = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} must be a number.", field=field_name)
    if num <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.", field=field_name)
    return num


def validate_positive_int(value, field_name, minimum=1):
    try:
        num = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} must be a whole number.", field=field_name)
    if num < minimum:
        raise ValidationError(f"{field_name} must be at least {minimum}.", field=field_name)
    return num
