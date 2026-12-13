from dotenv import load_dotenv
load_dotenv()
import jwt
from flask import Flask, app, g, jsonify, current_app, request
from app.config import DevelopmentConfig, TestingConfig, MigrationConfig, ProductionConfig
from flask_jwt_extended import JWTManager
from app.extensions import cache, db, migrate, limiter

jwt_manager = JWTManager()

def create_app(config_name="development", testing=None):
    app = Flask(__name__)
    app.config["CACHE_TYPE"] = "SimpleCache"
    app.config["CACHE_DEFAULT_TIMEOUT"] = 300
    app.config["RATELIMIT_STORAGE_URI"] = "memory://"
    
    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "migration": MigrationConfig,
         "production": ProductionConfig
    }
    app.config.from_object(config_map[config_name])
    if testing is not None:
        app.config.update("development")
    jwt_manager.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)
    

    @app.get("/health")
    def health_check():
        return {"status": "ok"}
        
    @app.before_request
    def load_current_user():
        path = request.path
        method = request.method

        if (
            path in ("/", "/health")
            or (path == "/login" and method == "POST")
            or (path == "/register" and method == "POST")
            or (path.startswith("/recipes") and method == "GET")
            or (path.startswith("/register") and method == "POST")
            ):

            return

        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid token"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"]
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.PyJWTError:
            return jsonify({"error": "Invalid token"}), 401

        g.user_id = int(payload["sub"])
        g.role = payload["role"]

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    from app.routes.recipes import my_recipes_bp, recipes_bp
    app.register_blueprint(
        recipes_bp,
        url_prefix="/recipes"
    )
    app.register_blueprint(
        my_recipes_bp,
        url_prefix="/my-recipes"
    )

    from app.routes.auth import auth_bp
    app.register_blueprint(
        auth_bp,
        url_prefix="/"
    )
    return app

