from flask import Blueprint, request, jsonify, send_file
from flask_login import login_required, current_user

from app.extensions import db
from app.models.container import Container
from app.models.optimization import OptimizationResult, OptimizationItem
from app.services.optimizer import optimize_container, CartonSpec
from app.services.report_service import build_pdf_report, build_excel_report
from app.utils.validators import ValidationError

optimize_bp = Blueprint("optimize", __name__, url_prefix="/api")


@optimize_bp.errorhandler(ValidationError)
def handle_validation_error(err):
    return jsonify({"error": err.message, "field": err.field}), 400


def _get_owned_container(container_id):
    return Container.query.filter_by(id=container_id, user_id=current_user.id).first()


def _get_owned_result(result_id):
    return OptimizationResult.query.filter_by(id=result_id, user_id=current_user.id).first()


@optimize_bp.route("/optimize/<int:container_id>", methods=["POST"])
@login_required
def run_optimization(container_id):
    container = _get_owned_container(container_id)
    if not container:
        return jsonify({"error": "Container not found."}), 404

    if not container.cartons:
        raise ValidationError("Add at least one carton before running an optimization.")

    specs = [
        CartonSpec(
            label=c.label,
            length=float(c.length_cm),
            width=float(c.width_cm),
            height=float(c.height_cm),
            weight=float(c.weight_kg),
            quantity=c.quantity,
            allow_rotation=c.allow_rotation,
            carton_id=c.id,
        )
        for c in container.cartons
    ]

    outcome = optimize_container(
        container_length=float(container.length_cm),
        container_width=float(container.width_cm),
        container_height=float(container.height_cm),
        max_weight=float(container.max_weight_kg),
        carton_specs=specs,
    )

    result = OptimizationResult(
        user_id=current_user.id,
        container_id=container.id,
        utilization_percent=outcome.utilization_percent,
        remaining_volume_cm3=max(outcome.container_volume - outcome.used_volume, 0),
        total_cartons_placed=outcome.placed_units,
        total_cartons_unplaced=outcome.total_units - outcome.placed_units,
        total_weight_kg=outcome.used_weight,
        efficiency_score=outcome.efficiency_score,
        algorithm="extreme-point-ffd",
    )
    db.session.add(result)
    db.session.flush()  # get result.id before adding items

    for box in outcome.placed:
        db.session.add(OptimizationItem(
            result_id=result.id,
            carton_id=box.carton_id,
            label=box.label,
            length_cm=box.dx,
            width_cm=box.dy,
            height_cm=box.dz,
            position_x=box.x,
            position_y=box.y,
            position_z=box.z,
            placed=True,
        ))

    # Group unplaced labels for a readable summary line-item
    from collections import Counter
    for label, count in Counter(outcome.unplaced).items():
        db.session.add(OptimizationItem(
            result_id=result.id,
            carton_id=None,
            label=f"{label} (x{count} unplaced)",
            length_cm=0, width_cm=0, height_cm=0,
            placed=False,
        ))

    db.session.commit()

    return jsonify({
        "message": "Optimization complete.",
        "result": result.to_dict(include_items=True),
    }), 201


@optimize_bp.route("/results", methods=["GET"])
@login_required
def list_results():
    search = request.args.get("search", "").strip().lower()
    results = (
        OptimizationResult.query.filter_by(user_id=current_user.id)
        .order_by(OptimizationResult.run_at.desc())
        .all()
    )
    data = [r.to_dict() for r in results]
    if search:
        data = [r for r in data if search in (r["container_name"] or "").lower()]
    return jsonify({"results": data})


@optimize_bp.route("/results/<int:result_id>", methods=["GET"])
@login_required
def get_result(result_id):
    result = _get_owned_result(result_id)
    if not result:
        return jsonify({"error": "Result not found."}), 404
    return jsonify({"result": result.to_dict(include_items=True)})


@optimize_bp.route("/results/<int:result_id>/export/pdf", methods=["GET"])
@login_required
def export_pdf(result_id):
    result = _get_owned_result(result_id)
    if not result:
        return jsonify({"error": "Result not found."}), 404
    buffer = build_pdf_report(result, result.container)
    return send_file(
        buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"optiload-result-{result_id}.pdf",
    )


@optimize_bp.route("/results/<int:result_id>/export/excel", methods=["GET"])
@login_required
def export_excel(result_id):
    result = _get_owned_result(result_id)
    if not result:
        return jsonify({"error": "Result not found."}), 404
    buffer = build_excel_report(result, result.container)
    return send_file(
        buffer,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=f"optiload-result-{result_id}.xlsx",
    )
