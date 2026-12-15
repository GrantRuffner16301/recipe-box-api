Note: Grant’s local copy for recipe-box-api

# Running the services separately

User accounts and recipe data use separate SQLite databases. The user service
owns registration, login, and the `users` table; the recipe service verifies
the user-service JWT using the same `JWT_SECRET` and stores only user IDs.

Initialize or upgrade the user database:

```bash
python -m user_app.init_db
```

Set `INITIAL_ADMIN_PASSWORD` to a secure value before initialization if a new
development admin account is needed. The default development account is
`admin` / `password1234`.

The recipe sample-data initializer assigns recipes to user ID `1` by default.
Set `RECIPE_SEED_USER_ID` to another account's ID if needed.

Upgrade the recipe database:

```bash
flask --app wsgi db upgrade
```

Run the services in separate terminals:

```bash
flask --app wsgi run --port 5000
flask --app user_app.wsgi run --port 5001
```

Registration and login are served at `http://127.0.0.1:5001/register` and
`http://127.0.0.1:5001/login`. Recipe endpoints remain on port 5000.
The recipe app's optional slow nutrition service defaults to port 5002; set
`SLOW_SERVICE_URL` if that service listens elsewhere.