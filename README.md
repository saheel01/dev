# Bootcamp Guestbook (flask-app)

The course web app for the DevOps bootcamp. It is a small **3-tier** application that we carry
end to end across all 11 days: run it by hand (Day 1), version it (Day 2), containerize it
(Days 3-5), test it in CI (Days 7-8), and deploy it to AWS (Days 9-11).

## The three tiers

```
browser  ->  nginx (web)  ->  Flask (app)  ->  Postgres (data)
```

| Tier | Folder | Job |
|------|--------|-----|
| Web  | `nginx/` | Reverse proxy: terminates HTTP, forwards to Flask. |
| App  | `app/`   | Flask + Gunicorn. Business logic and templates. |
| Data | `db/`    | Postgres schema/seed. The only stateful tier. |

## What it does
A guestbook: visitors leave a name + message, which is stored in Postgres and listed on the home page.

Endpoints:
- `GET  /` : HTML page with the list and a form
- `POST /entries` : add an entry
- `GET  /api/entries` : JSON list (used by the tests)
- `GET  /healthz` : health check (used for container healthchecks and monitoring)

## Project layout
```
flask-app/
├── app/
│   ├── __init__.py     app factory (config from env)
│   ├── db.py           shared SQLAlchemy instance
│   ├── models.py       Entry model
│   ├── routes.py       the endpoints above
│   └── templates/
│       └── index.html  the page
├── db/
│   └── init.sql        Postgres schema + seed row
├── nginx/
│   └── nginx.conf      reverse-proxy config (used from Day 4)
├── tests/
│   ├── conftest.py     pytest fixtures (SQLite test DB)
│   └── test_app.py     health, index, add/list, validation
├── wsgi.py             app entry point (flask run / gunicorn)
├── requirements.txt
├── .env.example        copy to .env (never commit .env)
└── .gitignore
```

## Run it by hand (Day 1)
```bash
python3 -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt

# App tier needs a data tier. Point it at your Postgres:
export DATABASE_URL=postgresql://appuser:secret@localhost:5432/appdb   # Windows PowerShell: $env:DATABASE_URL="..."

flask --app wsgi run --host 0.0.0.0 --port 5000
# open http://localhost:5000
```

If you do not set `DATABASE_URL`, the app falls back to a local SQLite file so you can click around
quickly. The bootcamp uses Postgres as the real data tier.

## Run the tests (Days 7-8)
```bash
pip install -r requirements.txt
pytest -q
```
The tests use a throwaway SQLite database, so they run anywhere with no Postgres needed.
In CI we also run them against a real Postgres service container.

## Run with Gunicorn (production-style)
```bash
gunicorn --bind 0.0.0.0:5000 wsgi:app
```

## For the instructor
Push this folder to a GitHub repo named `flask-app` (or your preferred name) and share the URL.
That is the repo students **fork** on Day 2. If you rename it, update the clone URLs in the Day 1
and Day 2 lab guides.

## Not here yet (built during the bootcamp)
- `Dockerfile` for the app tier (Day 3) and the nginx tier (Day 4)
- `docker-compose.yml` to bring all three tiers up together (Day 5)
- GitHub Actions workflows for CI/CD (Days 7-11)
