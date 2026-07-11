from datetime import datetime
from app.extensions import db


class Container(db.Model):
    __tablename__ = "containers"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    length_cm = db.Column(db.Numeric(8, 2), nullable=False)
    width_cm = db.Column(db.Numeric(8, 2), nullable=False)
    height_cm = db.Column(db.Numeric(8, 2), nullable=False)
    max_weight_kg = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    cartons = db.relationship(
        "Carton", backref="container", lazy=True, cascade="all, delete-orphan"
    )
    results = db.relationship(
        "OptimizationResult", backref="container", lazy=True, cascade="all, delete-orphan"
    )

    @property
    def volume_cm3(self):
        return float(self.length_cm) * float(self.width_cm) * float(self.height_cm)

    def to_dict(self, include_cartons=False):
        data = {
            "id": self.id,
            "name": self.name,
            "length_cm": float(self.length_cm),
            "width_cm": float(self.width_cm),
            "height_cm": float(self.height_cm),
            "max_weight_kg": float(self.max_weight_kg),
            "volume_cm3": self.volume_cm3,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_cartons:
            data["cartons"] = [c.to_dict() for c in self.cartons]
        return data
