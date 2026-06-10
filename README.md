# Issue Tracker API

This project is a FastAPI backend for tracking software issues. It lets users
register, log in, and manage issues with JWT authentication and role-based
permissions.

The API uses PostgreSQL for storage, SQLAlchemy for database models, Alembic for
database migrations, and Docker Compose for an easy local setup.

## What The Project Does

- Registers and logs in users.
- Creates JWT access tokens for authenticated requests.
- Gives the first registered user the `admin` role.
- Gives later registered users the `user` role.
- Allows admins to create, update, assign, and delete issues.
- Allows normal users to view issues they created or are assigned to.
- Allows normal users to update the status of assigned issues.
- Supports issue search, filtering, sorting, and pagination.

## Main API Areas

### User Routes

Base path: `/users`

- `POST /users/register` - create a new user and return an access token.
- `POST /users/login` - log in and return an access token.
- `GET /users/me` - return the current authenticated user's profile.
- `GET /users/demo` - demo endpoint.

### Issue Routes

Base path: `/issues`

All issue routes require a bearer token.

- `GET /issues/` - list issues with search, priority filter, sorting, and pagination.
- `GET /issues/{issue_id}` - get one issue by ID.
- `POST /issues/` - create an issue. Admin only.
- `PUT /issues/{issue_id}` - update an issue. Admins can update full issue details; users can only update status when allowed.
- `PATCH /issues/{issue_id}/status` - update issue status.
- `DELETE /issues/{issue_id}` - delete an issue. Admin only, and only for closed issues.

## Project Structure

```text
app/
  core/
    auth.py          Password hashing and verification
    database.py      SQLAlchemy database connection
    jwt_utils.py     JWT creation and authentication dependencies
  model/
    user_model.py    User database model and roles
    issuse_model.py  Issue database model, status, and priority enums
  routes/
    user.py          User registration, login, and profile routes
    issues.py        Issue CRUD routes
  schemas/
    user.py          Pydantic schemas for users and auth responses
    issues.py        Pydantic schemas for issue requests and responses
  service/
    issues.py        Issue business logic and database operations
  main.py            FastAPI app entry point

alembic/
  env.py             Alembic migration configuration
  versions/          Database migration files

docker-compose.yml   FastAPI and PostgreSQL services
Dockerfile           App container build
entrypoint.sh        Waits for DB, runs migrations, starts app
requirements.txt     Python dependencies
```

## Environment Variables

The app reads configuration from environment variables.

Required:

```env
DATABASE_URL=postgresql://user:password@localhost:5434/issue_tracker
SECRET_KEY=change-this-secret-key
```

Optional:

```env
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

When using Docker Compose, `DATABASE_URL` is already set for the app container:

```env
postgresql://user:password@db:5432/issue_tracker
```

You should still provide a `SECRET_KEY` before using authentication.
For Docker Compose, add it under the `app.environment` section in
`docker-compose.yml`:

```yaml
- SECRET_KEY=change-this-secret-key
```

## Run With Docker Compose

This is the easiest way to run the project because it starts both PostgreSQL and
the FastAPI app.

1. Start the containers:

```bash
docker compose up --build
```

2. Open the API:

```text
http://localhost:8000
```

3. Open the interactive Swagger documentation:

```text
http://localhost:8000/docs
```

The `entrypoint.sh` script waits for PostgreSQL, runs:

```bash
alembic upgrade head
```

and then starts the API with Uvicorn.

## Run Locally Without Docker

Make sure PostgreSQL is running and that a database named `issue_tracker`
exists.

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://user:password@localhost:5434/issue_tracker
SECRET_KEY=change-this-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

4. Run database migrations:

```bash
alembic upgrade head
```

5. Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

6. Visit:

```text
http://localhost:8000/docs
```

## Alembic Migrations

Alembic keeps the PostgreSQL database schema in sync with the SQLAlchemy models.

Run all migrations:

```bash
alembic upgrade head
```

Create a new migration after changing a model:

```bash
alembic revision --autogenerate -m "describe your change"
```

Rollback the latest migration:

```bash
alembic downgrade -1
```

The migration configuration in `alembic/env.py` reads `DATABASE_URL` from the
environment and uses the metadata from the app models.

## Basic Usage Flow

1. Register the first user with `POST /users/register`.
2. The first user becomes an admin automatically.
3. Copy the returned `access_token`.
4. In Swagger UI, click `Authorize` and enter:

```text
Bearer your_access_token
```

5. Use admin access to create issues with `POST /issues/`.
6. Register more users if you need assignees.
7. Use issue list filters such as `search`, `priority`, `sort_by`, `sort_order`,
   `page`, and `size` to find issues.

## Testing

If tests are added or available, run them with:

```bash
pytest
```

## Notes

- The API title is `Issue Tracker API`.
- The root endpoint `/` returns a welcome message.
- The protected endpoint `/protected` confirms that JWT authentication works.
- Passwords are hashed before storing them in the database.
- Issue IDs and user IDs are UUID strings.
