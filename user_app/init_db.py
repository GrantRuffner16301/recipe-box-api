import argparse

from argon2 import PasswordHasher
from flask_migrate import upgrade

from user_app import create_app
from user_app.extensions import db
from user_app.models import User


def initialize(config_name):
    app = create_app(config_name)
    with app.app_context():
        upgrade(directory=app.config["MIGRATIONS_DIR"])

        if User.query.count() == 0:
            db.session.add(
                User(
                    username="admin",
                    email="admin@example.com",
                    password_hash=PasswordHasher().hash(
                        app.config["INITIAL_ADMIN_PASSWORD"]
                    ),
                    role="admin",
                )
            )
            db.session.commit()
            print("Created the development admin account.")
    print(f"Initialized user database: {app.config['DATABASE_PATH']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        choices=("development", "testing", "migration", "production"),
        default="development",
    )
    initialize(parser.parse_args().config)
