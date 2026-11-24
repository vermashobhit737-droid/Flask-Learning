# 🧠 Learning Notes & Framework Mechanics

A living compendium of engineering concepts, framework internals, hidden mechanics, and practical commands learned while building this project. Kept in a concise, high-signal short note format.

---

## 📑 Quick Index
1. [Dynamic Root Paths (`basedir` & `__file__`)](#1-dynamic-root-paths-basedir--__file__)
2. [Python Representation Hook (`__repr__` vs `__str__`)](#2-python-representation-hook-__repr__-vs-__str__)
3. [Model Auto-Discovery in Migrations (`db.metadata`)](#3-model-auto-discovery-in-migrations-dbmetadata)
4. [Alembic Version Tracking via SQLite (`alembic_version`)](#4-alembic-version-tracking-via-sqlite-alembic_version)
5. [Password Hashing: Salts, Scrypt & One-Way Digests](#5-password-hashing-salts-scrypt--one-way-digests)
6. [Flask Application Context (`app.app_context()`)](#6-flask-application-context-appapp_context)
7. [Database Migrations as Git Operations (Mental Model)](#7-database-migrations-as-git-operations-mental-model)
8. [Automatic Table Naming (`PascalCase` ➔ `snake_case` & `__tablename__`)](#8-automatic-table-naming-pascalcase--snake_case--__tablename__)
9. [Active Migration vs History (`flask db current` vs `flask db history -i`)](#9-active-migration-vs-history-flask-db-current-vs-flask-db-history--i)

---

### 1. Dynamic Root Paths (`basedir` & `__file__`)
* **Reference:** `config.py`
  ```python
  basedir = os.path.abspath(os.path.dirname(__file__))
  ```
* **Key Takeaways:**
  * `__file__`: Bound to current file path (`config.py`).
  * `os.path.dirname(__file__)`: Parent directory.
  * `os.path.abspath(...)`: Normalizes to full system path (`c:\Developer\Sandbox`).
  * **Why it matters:** Anchors SQLite database (`app.db`) to the project root, regardless of which working directory launched the app.

---

### 2. Python Representation Hook (`__repr__` vs `__str__`)
* **Reference:** `app/models.py`
  ```python
  def __repr__(self):
      return f'<User {self.username}>'
  ```
* **Key Takeaways:**
  * **Fallback rule:** `print(obj)` looks for `__str__`, falls back to `__repr__`.
  * **Container rule:** Collections (`[user1, user2]`) and interactive REPLs (`flask shell`) **only** invoke `__repr__`.
  * **Security rule:** Never put secrets or hashes (`password_hash`) in `__repr__` — loggers and error trackers print `__repr__`.

---

### 3. Model Auto-Discovery in Migrations (`db.metadata`)
* **Reference:** `.flaskenv` ➔ `app/__init__.py` ➔ `db.metadata` ➔ `migrations/env.py`
* **Key Takeaways:**
  * Alembic does **not** scan files on disk for models.
  * Models inheriting `db.Model` register their schema into memory at `db.metadata` when imported.
  * If a model file is never imported in `app/__init__.py`, Alembic won't detect it: *"No changes in schema detected."*

---

### 4. Alembic Version Tracking via SQLite (`alembic_version`)
* **Reference:** `app.db`
* **Key Takeaways:**
  * `flask db upgrade` creates a 1-column, 1-row tracking table:
    ```sql
    CREATE TABLE alembic_version (version_num VARCHAR(32) PRIMARY KEY);
    ```
  * Holds exactly one hash (e.g. `af959baeb683`). Alembic checks this single hash against migration scripts in `migrations/versions/` to know the current database state.

---

### 5. Password Hashing: Salts, Scrypt & One-Way Digests
* **Reference:** `werkzeug.security` (`generate_password_hash`, `check_password_hash`)
* **Key Takeaways:**
  * **Format:** `scrypt:32768:8:1$salt$hash`
  * **Salt:** Random string appended before hashing. Defeats Rainbow Tables so identical passwords produce completely different hashes.
  * **Scrypt Params:** CPU/memory cost factor that slows down GPU/hardware brute-force attacks.
  * **Verification:** `check_password_hash` reads the stored salt/params, hashes the input password, and executes a constant-time comparison.

---

### 6. Flask Application Context (`app.app_context()`)
* **Reference:** Standalone scripts, test runners, Jupyter notebooks
* **Key Takeaways:**
  * Web requests automatically create and tear down context.
  * CLI/standalone scripts have no active request, causing:
    `RuntimeError: Working outside of application context.`
  * **Fix:**
    ```python
    with app.app_context():
        # db queries and current_app lookups work here
    ```

---

### 7. Database Migrations as Git Operations (Mental Model)
* **`flask db migrate -m "..."` &approx; `git commit`**
  * Compares in-memory models against the database. Writes a new snapshot script in `migrations/versions/`. Does **not** change the DB.
* **`flask db upgrade` &approx; `git push` / apply changes**
  * Runs the migration's `upgrade()` SQL on `app.db` and updates `alembic_version`.
* **`flask db downgrade` &approx; `git revert`**
  * Runs `downgrade()` SQL to reverse schema changes and rewinds the `alembic_version` pointer.

---

### 8. Automatic Table Naming (`PascalCase` ➔ `snake_case` & `__tablename__`)
* **Reference:** `app/models.py`, `app.db`
* **Key Takeaways:**
  * Flask-SQLAlchemy automatically converts class names using regex:
    ```
    PascalCase  ──>  snake_case
    User        ──>  user
    AddressAndPhone ──> address_and_phone
    ```
  * Lowercase or existing snake_case names remain unchanged (`class user` ➔ `user`).
  * **Custom Override:** Set `__tablename__ = 'users'` in the class to bypass automatic naming.

---

### 9. Active Migration vs History (`flask db current` vs `flask db history -i`)
* **Reference:** `flask db` CLI commands
* **Key Takeaways:**
  * **Why `history` still shows downgraded migrations:**
    Like `git log`, `flask db history` lists all migration files existing on disk. Downgrading rolls back the DB state, but does not delete files from `migrations/versions/`.
  * **How to check what is active right now:**
    * `flask db current` $\rightarrow$ prints the active revision hash (reads `alembic_version` in DB).
    * `flask db history -i` $\rightarrow$ shows full timeline with a **`(current)`** tag next to the active version and **`(head)`** next to the newest file.
