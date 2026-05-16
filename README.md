# Gunicorn 25.2.0 + psycopg pool regression

Minimal repro for a bug where Gunicorn 26.0.0 with `--worker-class asgi` and
Django's psycopg connection pool (`"OPTIONS": {"pool": True}`) causes requests
to hang or error after a few hits.

The regression first appeared in gunicorn 25.2.0, and was not solved completely in 26.0.0 as suggested in https://github.com/benoitc/gunicorn/issues/3576

## Setup

```bash
poetry install
poetry run python -m django migrate --settings=settings
```

## Reproduce the bug

Start Gunicorn:

```bash
poetry run gunicorn asgi:application --worker-class asgi --workers 1 --bind 0.0.0.0:8000
```

Then open the health endpoint in your browser or with curl a few times (usually 5) until it stops working:

```
http://localhost:8000/health/?format=json
```

Each successful response looks like:

```json
{"status": "ok", "ping_id": 42}
```

After a few requests the pool deadlocks / hangs and no further responses are returned.

## Observations

| Configuration | Works? |
|---|---|
| Gunicorn **25.1.0** + asgi worker + pool | ✅ |
| Gunicorn **26.0.0** + asgi worker + pool | ❌ hangs after a few requests |
| Gunicorn **26.0.0** + uvicorn worker + pool | ✅ |
| Gunicorn **26.0.0** + asgi worker + pool **disabled** | ✅ |

The bug is specific to the combination of Gunicorn 26.0.0's built-in asgi worker and Django's psycopg connection pool.



`GET /health/` runs a minimal ORM round-trip — `Ping.objects.acreate()` followed by
`Ping.objects.aget(pk=...)` — to exercise the async path through the psycopg pool.

## Files

| File | Purpose |
|---|---|
| `asgi.py` | Minimal Django ASGI app |
| `settings.py` | Django settings with `"OPTIONS": {"pool": True}` |
| `urls.py` | `GET /health/` → async ORM create + fetch |
| `ping_app/models.py` | `Ping` model (single `created_at` field) |
