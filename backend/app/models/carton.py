from app.extensions import db


class Carton(db.Model):
    __tablename__ = "cartons"

    id = db.Column(db.Integer, primary_key=True)
    container_id = db.Column(
        db.Integer, db.ForeignKey("containers.id"), nullable=False, index=True
    )
    label = db.Column(db.String(100), nullable=False)
    length_cm = db.Column(db.Numeric(8, 2), nullable=False)
    width_cm = db.Column(db.Numeric(8, 2), nullable=False)
    height_cm = db.Column(db.Numeric(8, 2), nullable=False)
    weight_kg = db.Column(db.Numeric(8, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    allow_rotation = db.Column(db.Boolean, nullable=False, default=True)

    @property
    def volume_cm3(self):
        return float(self.length_cm) * float(self.width_cm) * float(self.height_cm)

    def to_dict(self):
        return {
            "id": self.id,
            "container_id": self.container_id,
            "label": self.label,
            "length_cm": float(self.length_cm),
            "width_cm": float(self.width_cm),
            "height_cm": float(self.height_cm),
            "weight_kg": float(self.weight_kg),
            "quantity": self.quantity,
            "allow_rotation": self.allow_rotation,
            "volume_cm3": self.volume_cm3,
        }
