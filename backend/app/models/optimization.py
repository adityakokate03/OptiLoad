from datetime import datetime
from app.extensions import db


class OptimizationResult(db.Model):
    __tablename__ = "optimization_results"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    container_id = db.Column(
        db.Integer, db.ForeignKey("containers.id"), nullable=False, index=True
    )
    utilization_percent = db.Column(db.Numeric(5, 2), nullable=False)
    remaining_volume_cm3 = db.Column(db.Numeric(14, 2), nullable=False)
    total_cartons_placed = db.Column(db.Integer, nullable=False, default=0)
    total_cartons_unplaced = db.Column(db.Integer, nullable=False, default=0)
    total_weight_kg = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    efficiency_score = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    algorithm = db.Column(db.String(50), nullable=False, default="extreme-point-ffd")
    run_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship(
        "OptimizationItem", backref="result", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self, include_items=False):
        data = {
            "id": self.id,
            "container_id": self.container_id,
            "container_name": self.container.name if self.container else None,
            "utilization_percent": float(self.utilization_percent),
            "remaining_volume_cm3": float(self.remaining_volume_cm3),
            "total_cartons_placed": self.total_cartons_placed,
            "total_cartons_unplaced": self.total_cartons_unplaced,
            "total_weight_kg": float(self.total_weight_kg),
            "efficiency_score": float(self.efficiency_score),
            "algorithm": self.algorithm,
            "run_at": self.run_at.isoformat() if self.run_at else None,
        }
        if include_items:
            data["items"] = [i.to_dict() for i in self.items]
        return data


class OptimizationItem(db.Model):
    __tablename__ = "optimization_items"

    id = db.Column(db.Integer, primary_key=True)
    result_id = db.Column(
        db.Integer, db.ForeignKey("optimization_results.id"), nullable=False, index=True
    )
    carton_id = db.Column(db.Integer, db.ForeignKey("cartons.id"), nullable=True)
    label = db.Column(db.String(100), nullable=False)
    length_cm = db.Column(db.Numeric(8, 2), nullable=False)
    width_cm = db.Column(db.Numeric(8, 2), nullable=False)
    height_cm = db.Column(db.Numeric(8, 2), nullable=False)
    position_x = db.Column(db.Numeric(8, 2), nullable=True)
    position_y = db.Column(db.Numeric(8, 2), nullable=True)
    position_z = db.Column(db.Numeric(8, 2), nullable=True)
    placed = db.Column(db.Boolean, nullable=False, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "carton_id": self.carton_id,
            "label": self.label,
            "length_cm": float(self.length_cm),
            "width_cm": float(self.width_cm),
            "height_cm": float(self.height_cm),
            "position": (
                {
                    "x": float(self.position_x),
                    "y": float(self.position_y),
                    "z": float(self.position_z),
                }
                if self.placed
                else None
            ),
            "placed": self.placed,
        }
