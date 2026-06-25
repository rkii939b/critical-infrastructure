import os


class FlaskConfig:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql+psycopg2://postgres:postgres@localhost:5432/kritis_alarm_lab')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-me')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    JSON_SORT_KEYS = False
