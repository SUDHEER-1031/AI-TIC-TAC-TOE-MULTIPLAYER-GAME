from datetime import datetime
from . import db


class Match(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    opponent = db.Column(db.String(50), nullable=False)
    result = db.Column(db.String(10), nullable=False)
    mode = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    player = db.relationship("User", backref=db.backref("matches", lazy=True))
