from models import db
from datetime import datetime

class Quiz(db.Model):
    __tablename__ = 'quizzes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False) # Easy, Medium, Hard
    quiz_data_json = db.Column(db.Text, nullable=False) # Stores stringified raw generated structures
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    history = db.relationship('QuizHistory', backref='quiz', lazy=True, cascade="all, delete-orphan")

class QuizHistory(db.Model):
    __tablename__ = 'quiz_histories'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id', ondelete='CASCADE'), nullable=False)
    score_achieved = db.Column(db.Float, nullable=False)
    total_score = db.Column(db.Float, nullable=False)
    user_responses_json = db.Column(db.Text, nullable=False) # Exact tracking parameters
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow)