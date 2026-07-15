import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', '8f93a9e2c6d44c21b96a41f3e7b1a0d8')
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False 
    
    # Force configure your API key directly inside the application parameters
    GEMINI_API_KEY = 'AIzaSyYourActualSecretKeyHere'

    # Configure production file upload storage architectures
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # Strict 50MB payload upload ceiling limit