# IndiaEatZ accounts

React uses a same-origin REST API. Flask routes call the authentication service, which uses a SQLAlchemy repository backed by MySQL 8.4. Each user has one role. Roles and permissions share a many-to-many grant table. Sessions reference users and expire after one hour. The dashboard exposes account permissions. Catalog, ordering and product workflows belong to future modules.

## Project structure

- `backend/api/routes/` receives API requests and sends responses.
- `backend/api/` contains the app setup, database models, and services that apply account rules.
- `backend/api/login_repository.py` handles login lookups and sessions; `registration_repository.py` creates accounts; `repository.py` handles shared user and database tasks.
- `frontend/src/components/` contains reusable authentication and admin UI components; `pages/` contains dashboard pages; `services/` contains API access.
- `tests/` contains backend tests.
- `compose.yaml`, `requirements.txt` and the frontend package files stay at the repository root or frontend root respectively.

## Run locally with Docker

Install Docker Desktop, open PowerShell in the repository root, and create a local `.env` file once. This generates random secrets and does not overwrite an existing `.env`:

```powershell
if (-not (Test-Path .env)) {
  $random = [System.Security.Cryptography.RandomNumberGenerator]::Create()
  $mysqlBytes = New-Object byte[] 24
  $jwtBytes = New-Object byte[] 32
  $random.GetBytes($mysqlBytes)
  $random.GetBytes($jwtBytes)
  $mysqlPassword = -join ($mysqlBytes | ForEach-Object { $_.ToString("x2") })
  $jwtSecret = -join ($jwtBytes | ForEach-Object { $_.ToString("x2") })
  @(
    "MYSQL_PASSWORD=$mysqlPassword"
    "JWT_SECRET=$jwtSecret"
  ) | Set-Content -Path .env -Encoding ascii
  $random.Dispose()
}
docker compose up --build -d
```

Compose starts MySQL, the Flask API, and the Vite frontend. The API initializes a fresh database when it starts. Visit http://localhost:5173. Create the first admin account with `docker compose exec api flask --app backend.api create-admin admin@example.com`; the command prompts for a password. No default accounts exist.

Use `docker compose logs -f` to view service logs and `docker compose down` to stop the services. Database data remains in a Docker volume; `docker compose down -v` also deletes that data. This Compose setup is for local development only. It disables MySQL TLS on the private local container network and uses Flask's development server.

## Seed local dummy accounts

After initializing the database with `flask --app backend.api init-db`, run `backend/seed_dummy_data.sql` using the MySQL client. For example, from a shell that supports input redirection:

```sh
mysql --host=127.0.0.1 --port=3306 --user=indiaeatz --password indiaeatz < backend/seed_dummy_data.sql
```

The script is safe to rerun and only adds or refreshes its four sample accounts. They all use `Sid@123456789`: `customer@example.com`, `seller@example.com`, `pending-seller@example.com`, and `inactive@example.com`. These reserved example.com addresses pass the app's syntax validation but are not intended for email delivery. Do not use these accounts outside local development. This project currently has no product or order tables to seed.

## Run the API and frontend outside Docker

This option still uses Docker Compose for MySQL. Use Python 3.12 and Node 24. Create the `.env` file as above, then start only the database with `docker compose up -d mysql`. From the repository root, create a Python environment, install dependencies, initialize MySQL, and start Flask:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app backend.api init-db
flask --app backend.api create-admin admin@example.com
flask --app backend.api run
```

In another terminal run `cd frontend && npm ci && npm run dev`. Visit http://localhost:5173. The CLI prompts for the admin password.

Run `python -m pytest -q` for isolated SQLite tests or `TEST_MYSQL=1 python -m pytest -q` against a dedicated development MySQL schema. The latter creates missing tables and grants and removes generated test users. Run `npm run build` from frontend for static assets.

## REST API

Use JSON and include X-IndiaEatZ with value 1 on every mutation. Keep the session cookie between requests. Successful responses wrap the result in {"data": ...}. Errors use {"error":{"code":400,"message":"..."}}. User objects contain id, name, email, role, approved and active.

| Method and path | Input | Result |
| --- | --- | --- |
| POST /api/register | {"name":"Asha","email":"asha@example.com","password":"a long example phrase","role":"customer"} | 201 user. Roles customer and seller only. Names up to 80 characters and passwords 12–128 characters |
| POST /api/login | Email and password fields from registration | 200 user and HttpOnly access cookie |
| GET /api/me | Session cookie | 200 current user |
| POST /api/logout | Session cookie | 200 null. Revokes the current session |
| GET /api/dashboard/{role} | Own role, approved account | 200 array of permission names |
| GET /api/users?page=1 | Admin | 200 users, newest first, 50 per page |
| PATCH /api/users/{id} | Admin sends {"approved":true} for a seller or {"active":false} or {"active":true} for a non-admin | 200 updated user. Disabling revokes all sessions |

Expect 400 for invalid fields, 401 for failed authentication, 403 for denied access, 404 for unknown users, 409 for duplicate registration, 413 above 8 KiB, 415 for missing JSON content type and 429 for exceeding ten login or registration attempts per minute per IP per endpoint. Pending sellers can sign in and refresh their approval status. Protect future business endpoints with the protected decorator and the relevant permission name.

## Deployment

Serve frontend/dist and proxy /api on one HTTPS origin through a production WSGI server. Do not use the local Docker Compose settings in production. Remove LOCAL_HTTP and MYSQL_SSL=0, keep cross-origin requests disabled and preserve the custom header check for CSRF protection. Store a random JWT_SECRET and MYSQL_PASSWORD in a secret manager. Set MYSQL_HOST, MYSQL_PORT, MYSQL_USER and MYSQL_DATABASE as needed. Non-loopback connections require MYSQL_CA pointing to a trusted CA file for certificate and hostname verification. Use a separate schema owner for initialization and restrict runtime privileges to necessary reads and writes. init-db initializes a fresh schema only. Use versioned migrations before changing deployed tables.

Schedule flask --app backend.api clean-sessions to remove expired rows. Configure a shared LIMITER_URI and its driver for multiple workers and ensure the trusted proxy supplies the correct client IP. The local in-memory limiter is per process. Review email ownership verification, password recovery and admin MFA before public launch.

[Food photograph on Unsplash](https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=1400)
