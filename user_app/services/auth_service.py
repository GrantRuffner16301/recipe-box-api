from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask_jwt_extended import create_access_token

from user_app.extensions import db
from user_app.models import User

ph = PasswordHasher()


def get_user_by_username(username: str) -> User | None:
    return User.query.filter_by(username=username).first()


def create_user(username, email, password_hash):
    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
    )
    db.session.add(user)
    db.session.commit()
    return user.id


def register(username, email, password):
    existing_user = get_user_by_username(username)
    if existing_user is not None:
        return None

    password_hash = ph.hash(password)
    user_id = create_user(
        username=username,
        email=email,
        password_hash=password_hash,
    )

    return {
        "id": user_id,
        "username": username,
        "email": email,
    }


def login(username, password):
    user = get_user_by_username(username)
    if user is None:
        return None

    try:
        ph.verify(user.password_hash, password)
    except VerifyMismatchError:
        return None

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "username": user.username,
            "role": user.role,
        },
    )

    return {
        "access_token": access_token,
        "user": {
            "id": user.id,
            "username": user.username,
            "role": user.role,
        },
    }
