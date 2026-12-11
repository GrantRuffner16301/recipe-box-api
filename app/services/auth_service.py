from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from app.models import User 
from flask_jwt_extended import create_access_token
from app.extensions import db

ph = PasswordHasher()

def get_user_by_username(username: str) -> User | None:
    """
    Return the matching user or None if no user exists.
    """
    return User.query.filter_by(username=username).first()

def create_user(username, email, password_hash):
    """
    Create a new user and return the new user's ID.
    """
    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
    )
    db.session.add(user)
    db.session.commit()
    return user.id

def register(username, email, password):
    """
    Register a new user.

    Responsibilities:
    - Validate registration data.
    - Check if the user already exists.
    - Hash the password.
    - Use db.py helpers to create the user.

    Returns:
        Success information (user data, ID, token, etc.)
        or a failure signal if registration cannot be completed.
    """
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
    """
    Authenticate an existing user.

    Responsibilities:
    - Look up the user through db.py helpers.
    - Verify the password.
    - Create or retrieve authentication/session data.

    Returns:
        Success information (token, user data, etc.)
        or a failure signal if authentication fails.
    """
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