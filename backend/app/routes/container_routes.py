from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from app.extensions import db
from app.models.container import Container
from app.utils.validators import (
    ValidationError,
    require_fields,
    validate_positive_number,
)

container_bp = Blueprint("containers", __name__, url_prefix="/api/containers")


@container_bp.errorhandler(ValidationError)
def handle_validation_error(err):
    return jsonify({"error": err.message, "field": err.field}), 400


def _get_owned_container_or_404(container_id):
    container = Container.query.filter_by(id=container_id, user_id=current_user.id).first()
    if not container:
        return None
    return container


@container_bp.route("", methods=["GET"])
@login_required
def list_containers():
    search = request.args.get("search", "").strip().lower()
    query = Container.query.filter_by(user_id=current_user.id)
    containers = query.order_by(Container.created_at.desc()).all()
    if search:
        containers = [c for c in containers if search in c.name.lower()]
    return jsonify({"containers": [c.to_dict() for c in containers]})


@container_bp.route("", methods=["POST"])
@login_required
def create_container():
    data = request.get_json(silent=True) or {}
    require_fields(data, ["name", "length_cm", "width_cm", "height_cm", "max_weight_kg"])

    container = Container(
        user_id=current_user.id,
        name=data["name"].strip(),
        length_cm=validate_positive_number(data["length_cm"], "Length"),
        width_cm=validate_positive_number(data["width_cm"], "Width"),
        height_cm=validate_positive_number(data["height_cm"], "Height"),
        max_weight_kg=validate_positive_number(data["max_weight_kg"], "Max weight"),
    )
    db.session.add(container)
    db.session.commit()
    return jsonify({"message": "Container created.", "container": container.to_dict()}), 201


@container_bp.route("/<int:container_id>", methods=["GET"])
@login_required
def get_container(container_id):
    container = _get_owned_container_or_404(container_id)
    if not container:
        return jsonify({"error": "Container not found."}), 404
    return jsonify({"container": container.to_dict(include_cartons=True)})


@container_bp.route("/<int:container_id>", methods=["PUT"])
@login_required
def update_container(container_id):
    container = _get_owned_container_or_404(container_id)
    if not container:
        return jsonify({"error": "Container not found."}), 404

    data = request.get_json(silent=True) or {}
    if "name" in data:
        container.name = data["name"].strip()
    if "length_cm" in data:
        container.length_cm = validate_positive_number(data["length_cm"], "Length")
    if "width_cm" in data:
        container.width_cm = validate_positive_number(data["width_cm"], "Width")
    if "height_cm" in data:
        container.height_cm = validate_positive_number(data["height_cm"], "Height")
    if "max_weight_kg" in data:
        container.max_weight_kg = validate_positive_number(data["max_weight_kg"], "Max weight")

    db.session.commit()
    return jsonify({"message": "Container updated.", "container": container.to_dict()})


@container_bp.route("/<int:container_id>", methods=["DELETE"])
@login_required
def delete_container(container_id):
    container = _get_owned_container_or_404(container_id)
    if not container:
        return jsonify({"error": "Container not found."}), 404
    db.session.delete(container)
    db.session.commit()
    return jsonify({"message": "Container deleted."})
