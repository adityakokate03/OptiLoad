from functools import wraps
from flask import Blueprint, jsonify
from flask_login import login_required, current_user

from app.models.user import User
from app.models.container import Container
from app.models.optimization import OptimizationResult
from app.extensions import db

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            return jsonify({"error": "Admin access required."}), 403
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.route("/stats", methods=["GET"])
@login_required
@admin_required
def stats():
    total_users = User.query.count()
    total_containers = Container.query.count()
    total_optimizations = OptimizationResult.query.count()

    avg_utilization = db.session.query(
        db.func.avg(OptimizationResult.utilization_percent)
    ).scalar() or 0

    avg_efficiency = db.session.query(
        db.func.avg(OptimizationResult.efficiency_score)
    ).scalar() or 0

    return jsonify({
        "total_users": total_users,
        "total_containers": total_containers,
        "total_optimizations": total_optimizations,
        "avg_utilization_percent": round(float(avg_utilization), 2),
        "avg_efficiency_score": round(float(avg_efficiency), 2),
    })


@admin_bp.route("/users", methods=["GET"])
@login_required
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({"users": [u.to_dict() for u in users]})
