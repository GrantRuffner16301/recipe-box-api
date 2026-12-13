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
    favorites = db.relationship(
        "Favorite",
        back_populates="user",
        cascade="all, delete-orphan",
    )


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
    favorites = db.relationship(
        "Favorite",
        back_populates="recipe",
        cascade="all, delete-orphan",
    )
    
class Favorite(db.Model):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "recipe_id",
            name="unique_user_recipe_favorite",
        ),
    )
    user = db.relationship("User", back_populates="favorites")
    recipe = db.relationship("Recipe", back_populates="favorites")
    
    