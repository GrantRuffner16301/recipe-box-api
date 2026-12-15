# Architecture Overview

This project is split into **two backend services** that talk over HTTP and a shared JWT contract:

- **Users service** (`user_app`) – responsible for user accounts, authentication, and issuing JWTs.
- **Recipes service** (`app`) – responsible for recipe CRUD, visibility rules, and enforcing recipe ownership.

Each service is an independent Flask app with its own factory, configuration, database, and migrations.

---

## Services

### Users Service (`user_app`)

**Responsibilities**

- Register new users
- Authenticate users (login)
- Store password hashes and roles
- Issue JWT access tokens with user identity and role claims

**Key points**

- Runs on **port `5001`**.
- Has its **own app factory** (e.g. `user_app.create_app()`).
- Uses its **own config class** (e.g. `user_app.config.DevelopmentConfig`).
- Uses its **own SQLite database file**, e.g.:

  ```text
  instance/users_dev.db
  ```

- Schema is created via **its own migrations**, not by copying the monolith DB file.
- Existing monolith users are **not imported**; they must be re-registered through this service.

**Data it owns**

- `users` table (and any auth-related tables)
- Fields like `id`, `username`, `password_hash`, `role`, etc.

No other service reads this database directly.

---

### Recipes Service (`app`)

**Responsibilities**

- Create, read, update, and delete recipes
- Store recipe metadata and privacy flags
- Enforce recipe ownership and visibility based on JWT claims

**Key points**

- Runs on **port `5000`**.
- Has its own Flask factory (e.g. `app.create_app()` exposed by `wsgi`).
- Uses its own config and **separate** SQLite database file, e.g.:

  ```text
  instance/recipes_dev.db
  ```

- Schema is created via **its own migrations**.

**Data it owns**

- `recipes` table with fields like:
  - `id`
  - `title`
  - `ingredients=data`
  - `instructions
  - `is_private`
  - `user_id` (owner ID)
  - `skill_level`

The recipes service **does not** read the users database and does not depend on a `User` model to enforce ownership.

---

## Data Ownership and Boundaries

Data ownership is **service-local**:
- **Users service**
  - Owns all user/account data.
  - Other services must treat it as a black box and interact via HTTP and JWTs.

- **Recipes service**
  - Owns all recipe data.
  - Other services do not reach into its tables.

- **Gateway (future)**
  - Will not own any persistent data.
  - Only responsible for routing and composition (when added later).

> **Rule:** No service reads another service’s tables. Cross-service interactions go through HTTP APIs and JWTs, not direct DB access.

---

## Authentication and Authorization

### JWT Issuance (Users Service)

- On successful login, the users service issues a **JWT access token** that contains claims such as:
  - `sub` – user ID (string, e.g. `"13"`)
  - `username`
  - `role` – e.g. `"user"` or `"admin"`
  - Standard JWT fields (`iat`, `exp`, etc.)

- This token is signed with a secret known to the users service.  
- Other services (like recipes) verify the token using the shared secret.

### Ownership Enforcement (Recipes Service)

The recipes service does **not** talk to the users database. Instead, it:

1. Extracts and verifies the JWT from the `Authorization: Bearer <token>` header.
2. Pulls identity info from the token claims:
   - `user_id` (from `sub`)
   - `role` (e.g. `"user"` or `"admin"`)
3. Loads the recipe row from its own DB, which includes `recipe.user_id`.
4. Enforces access with logic similar to:

   ```python
   if recipe.user_id != user_id and role != "admin":
       # 403 Forbidden – recipe belongs to another user
   ```

This replaces the **old monolith behavior**, which relied on:

- A shared `User` + `Recipe` relationship in a single DB, and/or
- Ownership checks that queried the `User` table directly or used `recipe.user`.

Now, ownership is purely:
> **Recipe’s owner ID in the recipes DB**  
> vs  
> **User ID and role from the verified JWT claims**

No `User` query or cross-db relationship is needed in the recipes service.

---

## Databases and Migrations

Each service manages its own database and migrations:
- **Users DB**
  - File: `instance/users_dev.db`
  - Managed by: `user_app` migrations
  - Created and modified via migration commands run against the users service

- **Recipes DB**
  - File: `instance/recipes_dev.db`
  - Managed by: `app` migrations
  - Created and modified via migration commands run against the recipes service

Important constraints:
- Databases are **not** shared or reused between services.
- DB files are **not copied** from the old monolith.
- Changes to one service’s schema do not directly affect the other.

---

## Summary

- The project is split into two independent Flask services: **users** and **recipes**.
- Each service owns its **own** data, DB, factory, config, and migrations.
- Cross-service ownership is handled by:
  - An `user_id` (owner) column on recipes
  - JWT claims (`user_id`, `role`) from the users service
- Old relationship-based ownership (`Recipe` ↔ `User` in a shared DB) has been retired in favor of **ID + token claim comparison**, which respects microservice boundaries.