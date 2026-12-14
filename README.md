# College Tool (Lab 08)

## Run locally on Windows

Open PowerShell in this project folder and set local development values:

```powershell
$env:DATABASE_URL = "sqlite:///local.db"
$env:PASSWORD_PEPPER = "local-dev-password-pepper"
$env:SECRET_KEY = "local-dev-secret-key-change-this"
$env:JWT_KEY = "local-dev-jwt-secret-key-at-least-32-chars"
```

Install the project dependencies and start the Flask app:

```powershell
uv sync
uv run lab08
```

Open http://127.0.0.1:5000/ in a browser. On a fresh local database, the app
seeds demo users and classes. Sign in as `Johnny Test` with password `Zebra`
to view the student dashboard, or as `Dr. Stone` with password `Hello World`
to view the teacher dashboard. Stop the server with Ctrl+C.

The environment values above are for local development only. Do not use them
in production.

## Existing database migration

The app now tracks each enrollment's time so a course capacity reduction can
keep earlier enrollments and remove the newest ones. Before running this code
against an existing PostgreSQL database, back up the database and run
[`migrations/20261214_add_enrollment_order.sql`](./migrations/20261214_add_enrollment_order.sql)
once in that database's SQL editor. Existing rows do not have historical
enrollment times, so the migration assigns them a deterministic order by
student ID within each course. New enrollments are timestamped automatically.
Do not run this migration more than once.
