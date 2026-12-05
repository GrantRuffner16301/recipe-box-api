import sqlite3
from argon2 import PasswordHasher

ph = PasswordHasher()

conn = sqlite3.connect("recipes_dev.db")
cursor = conn.cursor()
password_hash = ph.hash("Password")

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    failed_logins INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT
)
""")

# Create recipes table
cursor.execute("""
CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    ingredients TEXT NOT NULL,
    instructions TEXT,
    is_public INTEGER NOT NULL DEFAULT 1,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
""")

# Create default admin if none exists
cursor.execute(
    "SELECT id FROM users WHERE username = ?",
    ("admin",)
)

if cursor.fetchone() is None:
    cursor.execute("""
        INSERT INTO users
        (username, email, password_hash, role)
        VALUES (?, ?, ?, ?)
    """, (
        "admin",
        "admin@example.com",
        ph.hash("admin123"),
        "admin"
    ))

user_id = cursor.lastrowid

# Seed 10 recipes
recipes = [
    ("Spaghetti", "Pasta, Sauce", "Boil pasta and add sauce.", "1", "1"),
    ("Grilled Cheese", "Bread, Cheese, Butter", "Butter bread and grill.", "1", "1"),
    ("Pancakes", "Flour, Eggs, Milk", "Mix and cook on griddle.", "1", "1"),
    ("Chicken Soup", "Chicken, Broth, Vegetables", "Simmer ingredients.", "1", "1"),
    ("Caesar Salad", "Lettuce, Croutons, Dressing", "Toss together.", "1", "1"),
    ("Beef Tacos", "Beef, Taco Shells, Lettuce", "Cook beef and assemble.", "1", "1"),
    ("Omelette", "Eggs, Cheese", "Whisk eggs and cook.", "1", "1"),
    ("Chocolate Cake", "Flour, Cocoa, Sugar", "Mix and bake.", "1", "1"),
    ("Pizza", "Dough, Sauce, Cheese", "Assemble and bake.", "1", "1"),
    ("Fruit Smoothie", "Banana, Berries, Yogurt", "Blend until smooth.", "1", "1")
]

for title, ingredients, instructions, is_public, user_id in recipes:
    cursor.execute("""
    INSERT INTO recipes
    (title, ingredients, instructions, is_public, user_id)
    VALUES (?, ?, ?, ?, ?)
    """, (
        title,
        ingredients,
        instructions,
        is_public,
        user_id
    ))

conn.commit()
conn.close()

print("recipes_dev.db initialized with 1 admin user and 10 recipes all public. Change admin password to something secure these are default values.")