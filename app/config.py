import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _database_path(env_name, default_name):
    path = os.getenv(env_name, default_name)
    if not os.path.isabs(path):
        path = os.path.join(BASE_DIR, path)
    return path


def _sqlite_uri(database_path):
    return f"sqlite:///{database_path}"


class Config:
    JWT_SECRET = os.getenv("JWT_SECRET", "development-secret")
    JWT_SECRET_KEY = JWT_SECRET
    RECIPE_SEED_USER_ID = int(os.getenv("RECIPE_SEED_USER_ID", "1"))
    SLOW_SERVICE_URL = os.getenv(
        "SLOW_SERVICE_URL",
        "http://127.0.0.1:5002",
    )
    DEBUG = False
    TESTING = False

class DevelopmentConfig(Config):
    DATABASE_PATH = _database_path("DATABASE_PATH", "instance/recipes_dev.db")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)
    DEBUG = True
    TESTING = False

class TestingConfig(Config):
    DATABASE_PATH = _database_path("TEST_DATABASE_PATH", "instance/recipes_test.db")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)
    DEBUG = False
    TESTING = True

class MigrationConfig(Config):
    DATABASE_PATH = _database_path(
        "MIGRATION_DATABASE_PATH",
        "instance/recipes_migrations_tmp.db",
    )
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)
    TESTING = False

class ProductionConfig(Config):
    DATABASE_PATH = _database_path("PRODUCTION_DATABASE_PATH", "instance/recipes_prod.db")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)
    DEBUG = False
    TESTING = False
    
    