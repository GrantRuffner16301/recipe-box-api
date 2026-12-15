from sqlalchemy import text
from user_app.extensions import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user", server_default=text("'user'"))
    failed_logins = db.Column(db.Integer, nullable=False, default=0, server_default=text("0"))
    locked_until = db.Column(db.String)

