
from sqlalchemy import or_
from app.models import Recipe, User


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
    user = User.query.filter_by(id=user_id).first()
    if user is None:
        return []

    recipes = get_recipes_for_user(user)

    return [
        {
            "id": recipe.id,
            "title": recipe.title,
            "ingredients": recipe.ingredients,
            "instructions": recipe.instructions,
            "is_public": bool(recipe.is_public),
            "user_id": recipe.user_id,
            "skill_level": recipe.skill_level,
        }
        for recipe in recipes
    ]

def get_recipes_for_user(user):
    """
    Return all recipes belonging to a user.
    """
    return sorted(
        user.recipes,
        key=lambda recipe: recipe.id,
        reverse=True
    )
    
def recipe_to_dict(recipe: Recipe) -> dict[str, int | str | bool | None]:
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
        "skill_level": recipe.skill_level,
    }
    