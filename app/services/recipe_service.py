
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from app.extensions import cache, db
from app.models import Favorite, Recipe


def _favorites_count_cache_key(recipe_id: int) -> str:
    return f"favorites_count:{recipe_id}"


def get_favorites_count(recipe_id: int) -> int:
    cache_key = _favorites_count_cache_key(recipe_id)
    cached_count = cache.get(cache_key)
    if cached_count is not None:
        return cached_count

    count = Favorite.query.filter_by(recipe_id=recipe_id).count()
    cache.set(cache_key, count, timeout=45)
    return count


def invalidate_favorites_count(recipe_id: int) -> None:
    cache.delete(_favorites_count_cache_key(recipe_id))


def add_favorite(user_id: int, recipe_id: int) -> tuple[Favorite, bool]:
    favorite = Favorite.query.filter_by(
        user_id=user_id,
        recipe_id=recipe_id,
    ).first()
    if favorite is not None:
        return favorite, False

    favorite = Favorite(user_id=user_id, recipe_id=recipe_id)
    db.session.add(favorite)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        favorite = Favorite.query.filter_by(
            user_id=user_id,
            recipe_id=recipe_id,
        ).first()
        if favorite is None:
            raise
        return favorite, False

    invalidate_favorites_count(recipe_id)
    return favorite, True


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
    recipes = (
        Recipe.query
        .filter_by(user_id=user_id)
        .order_by(Recipe.id.desc())
        .all()
    )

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

def recipe_to_dict(recipe: Recipe) -> dict[str, int | str | bool | None]:
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
        "skill_level": recipe.skill_level,
    }
    