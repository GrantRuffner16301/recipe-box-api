
from sqlalchemy import or_
from flask import jsonify
from app.models import Recipe

def get_visible_recipes_for_user(user):
    if user is None:
        return (
            Recipe.query
            .filter_by(is_public=1)
            .order_by(Recipe.title)
            .all()
        )

    return (
        Recipe.query
        .filter(or_(Recipe.is_public == 1, Recipe.user_id == user["id"]))
        .order_by(Recipe.title)
        .all()
    )

def get_my_recipes(user_id):
    recipes = get_recipes_for_user(user_id)

    return [
        {
            "id": recipe.id,
            "title": recipe.title,
            "ingredients": recipe.ingredients,
            "instructions": recipe.instructions,
            "is_public": bool(recipe.is_public),
            "user_id": recipe.user_id,
        }
        for recipe in recipes
    ]

def get_recipes_for_user(user_id):
    """
    Return all recipes belonging to a user.
    """
    return (
        Recipe.query
        .filter_by(user_id=user_id)
        .order_by(Recipe.id.desc())
        .all()
    )
    
def recipe_to_dict(recipe: Recipe) -> dict[str, int | str | bool | None]:
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
    }
    