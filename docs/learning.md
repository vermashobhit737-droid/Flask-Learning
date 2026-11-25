# 🧠 Learning Notes & Framework Mechanics

A living compendium of engineering concepts, framework internals, hidden mechanics, and practical commands learned while building this project. Kept in a concise, high-signal short note format.

---

## 📑 Quick Index
1. [Dynamic Root Paths (`basedir` & `__file__`)](#1-dynamic-root-paths-basedir--__file__)
2. [Python Representation Hook (`__repr__` vs `__str__`)](#2-python-representation-hook-__repr__-vs-__str__)
3. [Model Auto-Discovery in Migrations (`db.metadata`)](#3-model-auto-discovery-in-migrations-dbmetadata)
4. [Alembic Version Tracking via SQLite (`alembic_version`)](#4-alembic-version-tracking-via-sqlite-alembic_version)
5. [Password Hashing: Salts, Scrypt & One-Way Digests](#5-password-hashing-salts-scrypt--one-way-digests)
6. [Flask Application Context & Shell Execution](#6-flask-application-context--shell-execution)
7. [Database Migrations as Git Operations (Mental Model)](#7-database-migrations-as-git-operations-mental-model)
8. [Automatic Table Naming (`PascalCase` ➔ `snake_case` & `__tablename__`)](#8-automatic-table-naming-pascalcase--snake_case--__tablename__)
9. [Active Migration vs History (`flask db current` vs `flask db history -i`)](#9-active-migration-vs-history-flask-db-current-vs-flask-db-history--i)
10. [SQLAlchemy 2.0 Models, Defaults & Relationships](#10-sqlalchemy-20-models-defaults--relationships)
11. [SQLAlchemy Session Lifecycle & Query Execution Mechanics](#11-sqlalchemy-session-lifecycle--query-execution-mechanics)
12. [Relationship Queries (`u.posts.select()`) & Legacy 1.x vs. Modern 2.0](#12-relationship-queries-upostsselect--legacy-1x-vs-modern-20)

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

### 6. Flask Application Context & Shell Execution
* **Reference:** Standalone scripts, test runners, REPLs, Jupyter notebooks
* **What the Application Context Is:**
  * Flask extensions (like `db`) do not accept `app` as an argument on every call (`db.session.commit()`). Instead, they look up a global `current_app` proxy slot whenever they run.
  * Pushing the application context (`app.app_context().push()`) fills that active slot with your `app` instance so `db` knows dynamic settings like `SQLALCHEMY_DATABASE_URI`.
* **Automatic vs. Manual Context:**
  * **Web Requests:** Flask automatically wraps each incoming HTTP request in a `push()` and `pop()`.
  * **Raw Python REPL (`>>>`) vs PowerShell:** Running `python` inside PowerShell launches Python's raw interactive interpreter executing live in RAM (like a terminal Jupyter Notebook). No web request is running, so you must call `app.app_context().push()` once manually before running database commands.
  * **`flask shell`:** Opens the exact same `>>>` Python interpreter, but Flask **automatically pushes the application context** and pre-imports objects registered in `@app.shell_context_processor`.
* **Context Manager Syntax:**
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

---

### 10. SQLAlchemy 2.0 Models, Defaults & Relationships

* **Reference:** `app/models.py` (`User` & `Post` models)

#### A. Typing & Modern Declarative Syntax
* **Rule of Thumb:** Everything on the left side of `=` in an Annotated Declarative model definition must use a `Mapped` wrapper:
  * `so.Mapped[...]` for single columns, scalar types, or single related objects.
  * `so.WriteOnlyMapped[...]` for write-only collections.
* **`so.Mapped[...]`:** A Python type-hint wrapper telling both your IDE and SQLAlchemy what Python data type the attribute holds (`int`, `str`, `Optional[str]`, or a related model class).
* **`so.mapped_column(...)`:** Defines the actual physical column in the database table (replacing legacy `db.Column`), enforcing constraints like `primary_key=True`, `index=True`, `unique=True`, and `sa.ForeignKey(...)`.
* **Database Index (`index=True`):** Instructs the database to maintain a separate, sorted lookup structure (usually a **B-Tree**). Enables logarithmic-time filtering/sorting (e.g. chronological feed queries) rather than linear full-table scans.

#### B. Defaults, `lambda`, and Timezone-Aware UTC
```python
timestamp: so.Mapped[datetime] = so.mapped_column(
    index=True,
    default=lambda: datetime.now(timezone.utc)
)
```
* **Single Evaluation at Startup:** In Python, default argument expressions are evaluated **only once** when the module is imported. Writing `default=datetime.now(timezone.utc)` freezes the server's boot-up timestamp into memory and assigns that exact frozen timestamp to every future post.
* **Passing a Callable via `lambda`:** Passing `lambda: datetime.now(timezone.utc)` passes the *function itself*. SQLAlchemy invokes this callable fresh every time a new row is instantiated without an explicit value.
* **Timezone-Aware UTC:** `timezone.utc` attaches offset metadata to prevent ambiguities across local server timezones; all timestamps are stored in universal UTC and localized only on display.
* **Why Defaults Allow Overrides (Security Mental Model):** A model `default` is purely a database-level fallback. Allowing programmatic overrides is intentional so migrations or admins can backdate entries. Preventing regular users from spoofing timestamps is enforced at the route/form level (by never exposing a timestamp field in user inputs).

#### C. Relationships vs Foreign Keys (`so.relationship`)
```python
# User model (One-to-Many side)
posts: so.WriteOnlyMapped['Post'] = so.relationship(back_populates='author')

# Post model (Many-to-One side)
user_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(User.id), index=True)
author: so.Mapped[User] = so.relationship(back_populates='posts')
```
* **Relationships are Not Columns:** Unlike `ForeignKey`, `so.relationship()` creates **zero** database columns. It provides a high-level Python bridge so you can interact with model objects instead of manual `JOIN` queries or raw IDs.
* **Requires Model Instances:** Because `Post.author` is mapped to `User`, assigning to it expects an actual `User` object (e.g. `Post(body="...", author=current_user)`). Passing a raw string raises a type/ORM error.
* **Two-Way Sync (`back_populates`):** Pairing `back_populates='author'` on `User.posts` with `back_populates='posts'` on `Post.author` keeps both sides synchronized in memory. Setting `post.author = alice` automatically links the post into `alice.posts`.
* **Scalability with `WriteOnlyMapped` (vs `WriteOnlyCollection`):**
  * **The Crucial Difference:**
    * **`WriteOnlyMapped['Model']`**: The **type annotation wrapper** (subclass of `so.Mapped`) that SQLAlchemy's declarative table scanner expects on the model class. It tells the ORM engine: *"This attribute is an ORM-managed relationship that must behave as write-only."*
    * **`WriteOnlyCollection`**: The actual **runtime collection object** that gets returned when you access `user.posts` on an instance. You do *not* use it as the class-level type annotation.
  * **Why use write-only relationships?** Instead of loading potentially thousands of a user's posts into an eager Python list in memory at once, it treats the collection as an active query builder:
    * `user.posts.add(new_post)` $\rightarrow$ stages a post for insert.
    * `user.posts.select().where(...)` $\rightarrow$ constructs optimized, paginated SQL queries without memory bloat.

---

### 11. SQLAlchemy Session Lifecycle & Query Execution Mechanics

* **Reference:** `db.session`, `sa.select()`, `db.session.scalars()`, `db.session.get()`

#### A. The Session Staging Buckets (Unit of Work Pattern)
* `session.new`: Holds newly instantiated objects (`db.session.add(u)`). Triggers `INSERT` on commit.
* `session.dirty`: Holds modified tracked objects (e.g. `u.email = '...'`). Triggers `UPDATE` on commit.
* `session.deleted`: Holds objects marked via `db.session.delete(u)`. Triggers `DELETE` on commit.
* **Reads vs. Writes:** Queries (`sa.select`, `db.session.scalar`) are instant read operations; they execute immediately, never enter `session.new`, and do not wait for `commit()`.

#### B. The Autoflush & Rollback Mechanism
* **Autoflush:** When running a query with pending items in `session.new`, SQLAlchemy automatically triggers `flush()` to push changes into the DB's temporary transaction buffer so `select` can see uncommitted rows and generated primary keys (`id`).
* **Transaction Buffer & Rollback Efficiency:** 
  * Flushed operations live inside SQLite's temporary in-memory transaction buffer (WAL/journal) and are **not** written to the physical database file on disk yet.
  * Because no heavy disk I/O occurred, `rollback()` discards the buffer in memory near-instantaneously (microseconds).
  * Disk writes occur only when `db.session.commit()` permanently seals the transaction.

#### C. Consuming `ScalarResult` Streams
* **Why Streams Exist:** Queries return a streaming cursor (`ScalarResult`) instead of a full list by default to prevent crashing the server on large datasets.
* `.all()`: Consumes the entire stream into a standard Python list `[...]`.
* `.first()`: Grabs only the very first matching object (or `None` if nothing matched) without loading the rest of the stream.
* `.one()`: Expects strictly 1 result. Raises an exception if 0 results (`NoResultFound`) or 2+ results (`MultipleResultsFound`) are returned.
* `for item in result:`: Iterates through rows one-by-one as a cursor, maintaining constant low memory usage.

#### D. Primary Key Lookup Shortcut: `db.session.get()`
* **Syntax:** `db.session.get(Model, primary_key_value)`
* **Identity Map Cache:** Checks Python session RAM first. If already loaded, returns the instance in 0 ms without touching the database.
* **Clean `None` Fallback:** If the ID does not exist, it simply returns `None` instead of raising an exception.
* **Non-PK Queries:** If you want to search by anything other than the primary key (like `username` or `email`), you must use explicit query syntax:
  ```python
  query = sa.select(User).where(User.username == 'john')
  user = db.session.scalars(query).first()
  ```

---

### 12. Relationship Queries (`u.posts.select()`) & Legacy 1.x vs. Modern 2.0

* **Reference:** `app/models.py`, `flask shell`

#### A. Why `u.posts.select()` Takes No Arguments
* `sa.select(Post)` queries **all** posts in the entire table.
* `u.posts.select()` is a **pre-filtered query builder** on a `WriteOnlyMapped` relationship. Because it is accessed through a specific user instance `u`, it already knows the target model (`Post`) and the foreign key (`u.id`), automatically generating:
  ```sql
  SELECT * FROM post WHERE post.user_id = 1;
  ```
* You can still chain extra clauses onto it (e.g., `u.posts.select().order_by(Post.timestamp.desc())`).

#### B. `scalars()` vs. `commit()`
* **`commit()` (Writes):** Flushes pending `INSERT`/`UPDATE`/`DELETE` changes to disk and returns nothing.
* **`scalars()` (Reads):** Executes a `SELECT` query, unwraps single-column SQL tuples into clean Python objects, and changes nothing on disk.

#### C. Legacy SQLAlchemy 1.x (`Model.query`) vs. Modern 2.0 (`sa.select`)
| Operation | Legacy (1.x) | Modern (2.0) |
| :--- | :--- | :--- |
| **Get all** | `User.query.all()` | `db.session.scalars(sa.select(User)).all()` |
| **Filter one** | `User.query.filter_by(username='john').first()` | `db.session.scalars(sa.select(User).where(User.username == 'john')).first()` |
| **Related rows** | `u.posts` (eager list) or `u.posts.all()` (dynamic) | `db.session.scalars(u.posts.select()).all()` |

* **Why 2.0 replaced `Model.query`:**
  1. **Separation of Concerns:** Models stay pure data containers; all DB I/O goes through `db.session`.
  2. **Explicit SQL Syntax:** `sa.select()`, `.where()`, and `.order_by()` mirror actual SQL without hidden magic.
  3. **IDE & Type Checking:** Works cleanly with `so.Mapped` for accurate autocomplete and static analysis.

