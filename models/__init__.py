from flask_sqlalchemy import SQLAlchemy

# 1. Initialize the database instance core component
db = SQLAlchemy()

# 2. Explicitly import all models here to register them with SQLAlchemy's internal mapper
from models.user import User
from models.subject import Subject
from models.exam import Exam
from models.task import StudyTask  # <-- Changed from study_task to task
from models.quiz import Quiz, QuizHistory
from models.metrics import DailyAnalyticsLog