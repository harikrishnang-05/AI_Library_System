from app.extensions import db
from datetime import datetime

class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    transaction_id = db.Column(db.Integer)
    amount = db.Column(db.Float)
    payment_status = db.Column(db.String(20))
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)