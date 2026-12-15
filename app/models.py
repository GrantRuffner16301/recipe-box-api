from sqlalchemy import text

from app.extensions import db


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    ingredients = db.Column(db.String, nullable=False)
    instructions = db.Column(db.String)
    is_public = db.Column(db.Integer, nullable=False, default=1, server_default=text("1"))
    user_id = db.Column(db.Integer, nullable=False)
    skill_level = db.Column(db.String)
    favorites = db.relationship(
        "Favorite",
        back_populates="recipe",
        cascade="all, delete-orphan",
    )
    
class Favorite(db.Model):
    __tablename__ = "favorites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "recipe_id",
            name="unique_user_recipe_favorite",
        ),
    )
    recipe = db.relationship("Recipe", back_populates="favorites")
    
    