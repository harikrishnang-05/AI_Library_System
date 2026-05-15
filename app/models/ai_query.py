from app.extensions import db
from datetime import datetime

class AIQuery(db.Model):
    __tablename__ = "ai_queries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    query_text = db.Column(db.Text)
    response = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)