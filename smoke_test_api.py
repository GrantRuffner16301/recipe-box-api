from uuid import uuid4

from app import create_app
from user_app import create_app as create_user_app

app = create_app("testing")
client = app.test_client()
user_app = create_user_app("testing")
user_client = user_app.test_client()
suffix = uuid4().hex
user = {
    "username": f"smoke_{suffix}",
    "email": f"smoke_{suffix}@example.com",
    "password": "test-password-123",
}

register_response = user_client.post("/register", json=user)
assert register_response.status_code == 201, register_response.get_json()
print("POST /register:", register_response.status_code)

login_response = user_client.post(
    "/login",
    json={"username": user["username"], "password": user["password"]},
)
assert login_response.status_code == 200, login_response.get_json()
token = login_response.get_json()["access_token"]
print("POST /login:", login_response.status_code)

auth_headers = {"Authorization": f"Bearer {token}"}

public_recipes_response = client.get("/recipes")
assert public_recipes_response.status_code == 200, public_recipes_response.get_json()
public_recipes = public_recipes_response.get_json()
assert isinstance(public_recipes, list), public_recipes
assert all(recipe["is_public"] for recipe in public_recipes), public_recipes
print("GET /recipes (public):", public_recipes_response.status_code)

recipe_title = f"Smoke test recipe {suffix}"
recipe_response = client.post(
    "/recipes",
    json={
        "title": recipe_title,
        "ingredients": "test ingredients",
        "instructions": "test instructions",
    },
    headers=auth_headers,
)
assert recipe_response.status_code == 201, recipe_response.get_json()
recipe_id = recipe_response.get_json()["id"]
print("POST /recipes:", recipe_response.status_code)

favorites_count_response = client.get(
    f"/recipes/{recipe_id}/favorites_count",
)
assert favorites_count_response.status_code == 200, favorites_count_response.get_json()
assert favorites_count_response.get_json()["favorites_count"] == 0
print("GET /recipes/<id>/favorites_count:", favorites_count_response.status_code)

favorite_response = client.post(
    f"/recipes/{recipe_id}/favorite",
    headers=auth_headers,
)
assert favorite_response.status_code == 201, favorite_response.get_json()
assert favorite_response.get_json()["recipe_id"] == recipe_id
print("POST /recipes/<id>/favorite:", favorite_response.status_code)

favorites_count_response = client.get(
    f"/recipes/{recipe_id}/favorites_count",
)
assert favorites_count_response.status_code == 200, favorites_count_response.get_json()
assert favorites_count_response.get_json()["favorites_count"] == 1

duplicate_favorite_response = client.post(
    f"/recipes/{recipe_id}/favorite",
    headers=auth_headers,
)
assert duplicate_favorite_response.status_code == 409, duplicate_favorite_response.get_json()
print("POST /recipes/<id>/favorite (duplicate):", duplicate_favorite_response.status_code)
assert client.get(
    f"/recipes/{recipe_id}/favorites_count",
).get_json()["favorites_count"] == 1

unauthorized_response = client.get("/my-recipes")
assert unauthorized_response.status_code == 401, unauthorized_response.get_json()

my_recipes_response = client.get(
    "/my-recipes",
    headers=auth_headers,
)
assert my_recipes_response.status_code == 200, my_recipes_response.get_json()
assert [recipe["id"] for recipe in my_recipes_response.get_json()] == [
    recipe_id
]
print("GET /my-recipes:", my_recipes_response.status_code)

single_recipe_response = client.get(f"/recipes/{recipe_id}")
assert single_recipe_response.status_code == 200, single_recipe_response.get_json()
assert single_recipe_response.get_json()["id"] == recipe_id
print("GET /recipes/<id>:", single_recipe_response.status_code)

updated_title = f"{recipe_title} updated"
update_response = client.patch(
    f"/recipes/{recipe_id}",
    json={"title": updated_title, "ingredients": "updated ingredients"},
    headers=auth_headers,
)
assert update_response.status_code == 200, update_response.get_json()
assert update_response.get_json()["title"] == updated_title
assert update_response.get_json()["ingredients"] == "updated ingredients"
print("PATCH /recipes/<id>:", update_response.status_code)

delete_response = client.delete(
    f"/recipes/{recipe_id}",
    headers=auth_headers,
)
assert delete_response.status_code == 200, delete_response.get_json()
assert delete_response.get_json()["message"] == "recipe deleted"
print("DELETE /recipes/<id>:", delete_response.status_code)

missing_recipe_response = client.get(f"/recipes/{recipe_id}")
assert missing_recipe_response.status_code == 404, missing_recipe_response.get_json()
print("Recipe database:", app.config["DATABASE_PATH"])
print("User database:", user_app.config["DATABASE_PATH"])
