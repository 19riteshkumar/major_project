import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'smart-energy-secret-key-2026')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///energy_monitor.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    REPORT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reports')
