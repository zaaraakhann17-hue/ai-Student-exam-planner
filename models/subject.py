from models import db

class Subject(db.Model):
    __tablename__ = 'subjects'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    color_hex = db.Column(db.String(7), default='#6366f1') # Custom UI categorization
    chapter_count = db.Column(db.Integer, default=0)
    topic_count = db.Column(db.Integer, default=0)
    completion_percentage = db.Column(db.Float, default=0.0)

    exams = db.relationship('Exam', backref='subject', lazy=True, cascade="all, delete-orphan")
    tasks = db.relationship('StudyTask', backref='subject', lazy=True, cascade="all, delete-orphan")