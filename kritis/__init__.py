from flask import Flask
from dotenv import load_dotenv
from flask_migrate import Migrate
from .db.models import db
from .routes.pages import pages_bp
from .routes.api import api_bp
from .config import FlaskConfig

migrate = Migrate()


def create_app():
    load_dotenv()
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(FlaskConfig)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    return app
