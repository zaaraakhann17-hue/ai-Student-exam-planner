from models import db
from datetime import datetime

class DailyAnalyticsLog(db.Model):
    __tablename__ = 'daily_analytics_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    log_date = db.Column(db.Date, unique=True, nullable=False)
    hours_studied = db.Column(db.Float, default=0.0)
    tasks_completed = db.Column(db.Integer, default=0)
    productivity_score = db.Column(db.Integer, default=0) # Rated metrics index out of 100