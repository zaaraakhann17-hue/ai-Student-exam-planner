from models import db
from flask_login import UserMixin
from datetime import datetime

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    current_streak = db.Column(db.Integer, default=0)
    last_activity_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Cascade relationships to prevent orphan data records
    subjects = db.relationship('Subject', backref='user', lazy=True, cascade="all, delete-orphan")
    exams = db.relationship('Exam', backref='user', lazy=True, cascade="all, delete-orphan")
    tasks = db.relationship('StudyTask', backref='user', lazy=True, cascade="all, delete-orphan")
    quizzes = db.relationship('Quiz', backref='user', lazy=True, cascade="all, delete-orphan")
    quiz_histories = db.relationship('QuizHistory', backref='user', lazy=True, cascade="all, delete-orphan")