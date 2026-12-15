from app import create_app
from app.extensions import db
from app.models import Recipe

app = create_app("development")

with app.app_context():
    db.create_all()
    database_path = app.config["DATABASE_PATH"]
    seed_user_id = int(app.config.get("RECIPE_SEED_USER_ID", 1))

    recipes = [
        ("Spaghetti", "Pasta, Sauce", "Boil pasta and add sauce.", 1, "Easy"),
        ("Grilled Cheese", "Bread, Cheese, Butter", "Butter bread and grill.", 2, ":Super Easy"),
        ("Pancakes", "Flour, Eggs, Milk", "Mix and cook on griddle.", 1, "Easy"),
        ("Chicken Soup", "Chicken, Broth, Vegetables", "Simmer ingredients.", 1, "Decent"),
        ("Caesar Salad", "Lettuce, Croutons, Dressing", "Toss together.", 2, "Easy"),
        ("Beef Tacos", "Beef, Taco Shells, Lettuce", "Cook beef and assemble.", 1, "Easy"),
        ("Omelette", "Eggs, Cheese", "Whisk eggs and cook.", 2, "Easy"),
        ("Chocolate Cake", "Flour, Cocoa, Sugar", "Mix and bake.", 1, "Fun"),
        ("Pizza", "Dough, Sauce, Cheese", "Assemble and bake.", 2, "Easy"),
        ("Fruit Smoothie", "Banana, Berries, Yogurt", "Blend until smooth.", 1, "Not Hard"),
    ]

    for title, ingredients, instructions, is_public, skill_level in recipes:
        existing_recipe = Recipe.query.filter_by(
            title=title,
            user_id=seed_user_id,
        ).first()
        if existing_recipe is None:
            db.session.add(
                Recipe(
                    title=title,
                    ingredients=ingredients,
                    instructions=instructions,
                    is_public=is_public,
                    user_id=seed_user_id,
                    skill_level=skill_level,
                )
            )

    db.session.commit()

print(f"{database_path} initialized with 10 sample recipes.")
