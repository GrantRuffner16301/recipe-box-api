from sqlalchemy import text
from app.extensions import db

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user", server_default=text("'user'"))
    failed_logins = db.Column(db.Integer, nullable=False, default=0, server_default=text("0"))
    locked_until = db.Column(db.String)
    recipes = db.relationship("Recipe", back_populates="user")


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String)
    is_public = db.Column(db.Integer, nullable=False, default=1, server_default=text("1"))
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    skill_level = db.Column(db.String)
    user = db.relationship("User", back_populates="recipes")