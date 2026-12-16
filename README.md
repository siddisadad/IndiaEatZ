# IndiaEatZ accounts

React uses a same-origin REST API. Flask routes call the authentication service, which uses a SQLAlchemy repository backed by MySQL 8.4. Each user has one role. Roles and permissions share a many-to-many grant table. Sessions reference users and expire after one hour. The dashboard exposes account permissions. Catalog, ordering and product workflows belong to future modules.

## Local setup

Use Python 3.12, Node 24, Docker Compose and OpenSSL. Run from the repository root. Generate .env only on first setup. This workspace already has a local .env and initialized MySQL volume.

```sh
umask 077
printf 'MYSQL_PASSWORD=%s\nJWT_SECRET=%s\nLOCAL_HTTP=1\n' "$(openssl rand -hex 24)" "$(openssl rand -hex 32)" > .env
docker compose up -d
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Once MySQL is ready
flask --app api init-db
flask --app api create-admin admin@example.com
flask --app api run
```

In another terminal run `cd web && npm ci && npm run dev`. Visit http://localhost:5173. Use a real admin address in place of the example. The CLI prompts for the password. No default accounts exist.

Run `python -m pytest -q` for isolated SQLite tests or `TEST_MYSQL=1 python -m pytest -q` against a dedicated development MySQL schema. The latter creates missing tables and grants and removes generated test users. Run `npm run build` from web for static assets.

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

Serve web/dist and proxy /api on one HTTPS origin through a production WSGI server. Remove LOCAL_HTTP, keep cross-origin requests disabled and preserve the custom header check for CSRF protection. Store a random JWT_SECRET and MYSQL_PASSWORD in a secret manager. Set MYSQL_HOST, MYSQL_PORT, MYSQL_USER and MYSQL_DATABASE as needed. Non-loopback connections require MYSQL_CA pointing to a trusted CA file for certificate and hostname verification. Use a separate schema owner for initialization and restrict runtime privileges to necessary reads and writes. init-db initializes a fresh schema only. Use versioned migrations before changing deployed tables.

Schedule flask --app api clean-sessions to remove expired rows. Configure a shared LIMITER_URI and its driver for multiple workers and ensure the trusted proxy supplies the correct client IP. The local in-memory limiter is per process. Review email ownership verification, password recovery and admin MFA before public launch.

[Food photograph on Unsplash](https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=1400)
