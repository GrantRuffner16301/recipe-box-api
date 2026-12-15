from dotenv import load_dotenv

load_dotenv()

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from user_app.config import (
    DevelopmentConfig,
    MigrationConfig,
    ProductionConfig,
    TestingConfig,
)
from user_app.extensions import db, limiter, migrate

jwt_manager = JWTManager()


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object({
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "migration": MigrationConfig,
        "production": ProductionConfig,
    }[config_name])

    db.init_app(app)
    migrate.init_app(
        app,
        db,
        directory=app.config["MIGRATIONS_DIR"],
    )
    jwt_manager.init_app(app)
    limiter.init_app(app)

    @app.get("/health")
    def health_check():
        return jsonify({"status": "ok"})

    from user_app.routes.auth import auth_bp

    app.register_blueprint(auth_bp)
    return app