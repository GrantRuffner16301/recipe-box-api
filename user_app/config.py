import os


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIGRATIONS_DIR = os.path.join(os.path.dirname(__file__), "migrations")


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
    MIGRATIONS_DIR = MIGRATIONS_DIR
    INITIAL_ADMIN_PASSWORD = os.getenv(
        "INITIAL_ADMIN_PASSWORD",
        "password1234",
    )
    RATELIMIT_STORAGE_URI = "memory://"
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DATABASE_PATH = _database_path("USER_DATABASE_PATH", "instance/users_dev.db")
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)
    DEBUG = True


class TestingConfig(Config):
    DATABASE_PATH = _database_path(
        "USER_TEST_DATABASE_PATH",
        "instance/users_test.db",
    )
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)
    TESTING = True


class MigrationConfig(Config):
    DATABASE_PATH = _database_path(
        "USER_MIGRATION_DATABASE_PATH",
        "instance/users_migrations_tmp.db",
    )
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)


class ProductionConfig(Config):
    DATABASE_PATH = _database_path(
        "USER_PRODUCTION_DATABASE_PATH",
        "instance/users_prod.db",
    )
    SQLALCHEMY_DATABASE_URI = _sqlite_uri(DATABASE_PATH)