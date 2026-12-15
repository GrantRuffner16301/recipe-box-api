import time

from flask import Blueprint, request, jsonify, current_app, g
from ..services.recipe_service import (
    add_favorite,
    get_favorites_count,
    invalidate_favorites_count,
    get_my_recipes,
    get_visible_recipes_for_user,
    recipe_to_dict,
)
from app.extensions import db
from app.models import Recipe
from sqlalchemy.exc import IntegrityError
import jwt
from app.extensions import cache
import asyncio
import httpx

recipes_bp = Blueprint("recipes", __name__)
my_recipes_bp = Blueprint("my_recipes", __name__)

@cache.cached(timeout=30, key_prefix="recipes_list")
@recipes_bp.get("")
def list_recipes():
    user = {
        "id": getattr(g, "user_id", None),
        "role": getattr(g, "role", None),
    } if hasattr(g, "user_id") else None

    recipes = get_visible_recipes_for_user(user)

    return jsonify([recipe_to_dict(recipe) for recipe in recipes])

@my_recipes_bp.get("")
def my_recipes():
    return jsonify(get_my_recipes(g.user_id)), 200
   
@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()

    if recipe is None:
        return jsonify({
            "error": "recipe not found"
        }), 404

    recipe_data = recipe_to_dict(recipe)

    # Public recipes can be viewed by anyone
    if recipe.is_public:
        return jsonify(recipe_data), 200

    # Private recipe below

    auth_header = request.headers.get(
        "Authorization"
    )

    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({
            "error": "authentication required",
            "message": "Please log in to view this private recipe."
        }), 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"]
        )

        user_id = int(payload["sub"])
        role = payload["role"]

    except jwt.ExpiredSignatureError:
        return jsonify({
            "error": "token expired",
            "message": "Your session has expired. Please log in again."
        }), 401

    except jwt.PyJWTError:
        return jsonify({
            "error": "invalid token",
            "message": "Please log in again."
        }), 401

    if recipe.user_id != user_id and role != "admin":
        return jsonify({
            "error": "forbidden",
            "message": "This recipe is private and belongs to another user."
        }), 403

    cache.delete("recipes_list")
    return jsonify(recipe_data), 200


@recipes_bp.get("/<int:recipe_id>/favorites_count")
def favorites_count(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    return jsonify({
        "recipe_id": recipe_id,
        "favorites_count": get_favorites_count(recipe_id),
    }), 200


@recipes_bp.post("/<int:recipe_id>/favorite")
def favorite_recipe(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    favorite, created = add_favorite(g.user_id, recipe_id)
    if not created:
        return jsonify({"error": "recipe already a favorite"}), 409

    return jsonify({
        "id": favorite.id,
        "user_id": favorite.user_id,
        "recipe_id": favorite.recipe_id,
    }), 201


@recipes_bp.post("")
def create_recipe():
    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "Missing or invalid token"}), 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"]
        )
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token expired"}), 401
    except jwt.PyJWTError:
        return jsonify({"error": "Invalid token"}), 401

    user_id = int(payload["sub"])
    role = payload["role"]

    data = request.get_json(silent=True)

    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify(
            {"error": "title and ingredients are required"}
        ), 400

    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions", ""),
        is_public=1 if data.get("is_public", True) else 0,
        user_id=user_id,
        skill_level=data.get("skill_level", ""),
    )
    db.session.add(recipe)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(
            {"error": "a recipe with that title already exists"}
        ), 409
        cache.delete("recipes_list")
    return jsonify(recipe_to_dict(recipe)), 201

@recipes_bp.patch("/<int:recipe_id>")
def update_recipe(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if (
        recipe.user_id != g.user_id
        and g.role != "admin"
    ):
        return jsonify({"error": "forbidden",
            "message": (
                "You can only modify your own recipes unless you are an administrator."
            )
        }), 403

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    for column in ("title", "ingredients", "instructions"):
        if column in data:
            setattr(recipe, column, data[column])

    if "is_public" in data:
        recipe.is_public = 1 if data["is_public"] else 0

    if "skill_level" in data:
        recipe.skill_level = data["skill_level"]

    if not any(
        column in data
        for column in ("title", "ingredients", "instructions", "is_public", "skill_level")
    ):
        return jsonify({"error": "nothing to update"}), 400

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409
    cache.delete("recipes_list")
    return jsonify(recipe_to_dict(recipe)), 200

@recipes_bp.delete("/<int:recipe_id>")
def delete_recipe(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if (
        recipe.user_id != g.user_id
        and g.role != "admin"
    ):
        return jsonify({
            "error": "forbidden",
            "message": (
                "You can only delete your own recipes unless you are an administrator."
            )
        }), 403

    db.session.delete(recipe)
    db.session.commit()
    cache.delete("recipes_list")
    invalidate_favorites_count(recipe_id)

    return jsonify({
        "message": "recipe deleted"
    }), 200

@recipes_bp.get("/async-test")
async def async_test():
    base_url = current_app.config["SLOW_SERVICE_URL"]

    start = time.perf_counter()
    recipe = Recipe.query.all()

    async with httpx.AsyncClient() as client:
        responses = await asyncio.gather(
            client.get(f"{base_url}/nutrition/eggs"),
            client.get(f"{base_url}/nutrition/milk"),
            client.get(f"{base_url}/nutrition/bread"),
        )
        
    elapsed = round(time.perf_counter() - start, 3)

    return jsonify({
        "status_codes": [response.status_code for response in responses],
        "elapsed_seconds": elapsed
    })
    
    
    #  time curl http://127.0.0.1:5000/recipes/async-test


async def fetch_nutrition(client, base_url, label, ingredient):
    start = time.perf_counter()

    try:
        response = await asyncio.wait_for(
            client.get(f"{base_url}/nutrition/{ingredient}"),
            timeout=1.01
        )

        elapsed = round(time.perf_counter() - start, 3)
        print(f"{label}: {response.status_code}")
        
        return {
            label: {
                "ingredient": ingredient,
                "status": response.status_code,
                "elapsed_seconds": elapsed
            }
        }

    except (asyncio.TimeoutError, httpx.ConnectError):
        elapsed = round(time.perf_counter() - start, 3)
        print(f"{label}: Timed Out or Unavailable")
        
        return {
            label: {
                "ingredient": ingredient,
                "status": "Timed Out or Unavailable",
                "elapsed_seconds": elapsed
            }
        }

@recipes_bp.get("/bulk")
async def bulk():
    base_url = current_app.config["SLOW_SERVICE_URL"]
    start = time.perf_counter()
    
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            fetch_nutrition(client, base_url, "Request 1", "milk"),
            fetch_nutrition(client, base_url, "Request 2", "eggs"),
            fetch_nutrition(client, base_url, "Request 3", "bread"),
        )
    total_elapsed = round(time.perf_counter() - start, 3)

    return jsonify({
    "total_elapsed_seconds": total_elapsed,
    "results": results
    }),200
