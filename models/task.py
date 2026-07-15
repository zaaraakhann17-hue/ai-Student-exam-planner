from models import db
from datetime import datetime

class StudyTask(db.Model):
    __tablename__ = 'study_tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id', ondelete='CASCADE'), nullable=False)
    task_title = db.Column(db.String(200), nullable=False)
    priority = db.Column(db.String(20), default='Medium')
    due_date = db.Column(db.Date, nullable=False)
    estimated_hours = db.Column(db.Float, default=1.0)
    completion_percentage = db.Column(db.Integer, default=0) # 0 to 100
    status = db.Column(db.String(20), default='Pending') # Pending, In Progress, Completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)