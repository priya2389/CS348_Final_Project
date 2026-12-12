from flask import Flask

from .config import Config
from .db import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # initializing/connecting to db
    db.init_app(app)

    from .routes.main import bp as main_bp
    from .routes.meal_plan import bp as meal_plan_bp
    from .routes.recipes import bp as recipes_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(recipes_bp)
    app.register_blueprint(meal_plan_bp)

    return app
