from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from app.extensions import db
from app.models.container import Container
from app.models.carton import Carton
from app.utils.validators import (
    ValidationError,
    require_fields,
    validate_positive_number,
    validate_positive_int,
)

carton_bp = Blueprint("cartons", __name__, url_prefix="/api")


@carton_bp.errorhandler(ValidationError)
def handle_validation_error(err):
    return jsonify({"error": err.message, "field": err.field}), 400


def _get_owned_container(container_id):
    return Container.query.filter_by(id=container_id, user_id=current_user.id).first()


def _get_owned_carton(carton_id):
    return (
        Carton.query.join(Container)
        .filter(Carton.id == carton_id, Container.user_id == current_user.id)
        .first()
    )


@carton_bp.route("/containers/<int:container_id>/cartons", methods=["GET"])
@login_required
def list_cartons(container_id):
    container = _get_owned_container(container_id)
    if not container:
        return jsonify({"error": "Container not found."}), 404
    return jsonify({"cartons": [c.to_dict() for c in container.cartons]})


@carton_bp.route("/containers/<int:container_id>/cartons", methods=["POST"])
@login_required
def add_carton(container_id):
    container = _get_owned_container(container_id)
    if not container:
        return jsonify({"error": "Container not found."}), 404

    data = request.get_json(silent=True) or {}
    require_fields(data, ["label", "length_cm", "width_cm", "height_cm", "weight_kg"])

    length = validate_positive_number(data["length_cm"], "Length")
    width = validate_positive_number(data["width_cm"], "Width")
    height = validate_positive_number(data["height_cm"], "Height")

    if length > float(container.length_cm) and width > float(container.length_cm):
        pass  # dimension-vs-container cross validation happens at optimize time (allows rotation)

    carton = Carton(
        container_id=container.id,
        label=data["label"].strip(),
        length_cm=length,
        width_cm=width,
        height_cm=height,
        weight_kg=validate_positive_number(data["weight_kg"], "Weight"),
        quantity=validate_positive_int(data.get("quantity", 1), "Quantity"),
        allow_rotation=bool(data.get("allow_rotation", True)),
    )
    db.session.add(carton)
    db.session.commit()
    return jsonify({"message": "Carton added.", "carton": carton.to_dict()}), 201


@carton_bp.route("/cartons/<int:carton_id>", methods=["PUT"])
@login_required
def update_carton(carton_id):
    carton = _get_owned_carton(carton_id)
    if not carton:
        return jsonify({"error": "Carton not found."}), 404

    data = request.get_json(silent=True) or {}
    if "label" in data:
        carton.label = data["label"].strip()
    if "length_cm" in data:
        carton.length_cm = validate_positive_number(data["length_cm"], "Length")
    if "width_cm" in data:
        carton.width_cm = validate_positive_number(data["width_cm"], "Width")
    if "height_cm" in data:
        carton.height_cm = validate_positive_number(data["height_cm"], "Height")
    if "weight_kg" in data:
        carton.weight_kg = validate_positive_number(data["weight_kg"], "Weight")
    if "quantity" in data:
        carton.quantity = validate_positive_int(data["quantity"], "Quantity")
    if "allow_rotation" in data:
        carton.allow_rotation = bool(data["allow_rotation"])

    db.session.commit()
    return jsonify({"message": "Carton updated.", "carton": carton.to_dict()})


@carton_bp.route("/cartons/<int:carton_id>", methods=["DELETE"])
@login_required
def delete_carton(carton_id):
    carton = _get_owned_carton(carton_id)
    if not carton:
        return jsonify({"error": "Carton not found."}), 404
    db.session.delete(carton)
    db.session.commit()
    return jsonify({"message": "Carton deleted."})
