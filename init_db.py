from argon2 import PasswordHasher
from app import create_app
from app.extensions import db
from app.models import Recipe, User

ph = PasswordHasher()

app = create_app("testing")

with app.app_context():
    db.create_all()
    database_path = app.config["DATABASE_PATH"]
    admin = User.query.filter_by(username="admin").first()

    if admin is None:
        admin = User(
            username="admin",
            email="admin@example.com",
            password_hash=ph.hash("admin123"),
            role="admin",
        )
        db.session.add(admin)
        db.session.flush()

    recipes = [
        ("Spaghetti", "Pasta, Sauce", "Boil pasta and add sauce.", 1),
        ("Grilled Cheese", "Bread, Cheese, Butter", "Butter bread and grill.", 1),
        ("Pancakes", "Flour, Eggs, Milk", "Mix and cook on griddle.", 1),
        ("Chicken Soup", "Chicken, Broth, Vegetables", "Simmer ingredients.", 1),
        ("Caesar Salad", "Lettuce, Croutons, Dressing", "Toss together.", 1),
        ("Beef Tacos", "Beef, Taco Shells, Lettuce", "Cook beef and assemble.", 1),
        ("Omelette", "Eggs, Cheese", "Whisk eggs and cook.", 1),
        ("Chocolate Cake", "Flour, Cocoa, Sugar", "Mix and bake.", 1),
        ("Pizza", "Dough, Sauce, Cheese", "Assemble and bake.", 1),
        ("Fruit Smoothie", "Banana, Berries, Yogurt", "Blend until smooth.", 1),
    ]

    for title, ingredients, instructions, is_public in recipes:
        existing_recipe = Recipe.query.filter_by(
            title=title,
            user_id=admin.id,
        ).first()
        if existing_recipe is None:
            db.session.add(
                Recipe(
                    title=title,
                    ingredients=ingredients,
                    instructions=instructions,
                    is_public=is_public,
                    user_id=admin.id,
                )
            )

    db.session.commit()

print(f"{database_path} initialized with 1 admin user and 10 public recipes. Change the admin password to something secure; these are default values.")
