# admin-api

A tiny Flask admin API used as a testbed for pre-merge code review.

## Files

- `app.py` — the admin API. `POST /admin/tenants/<id>/purge` irreversibly drops
  a tenant's data and is gated by an admin session. `GET /whoami` reports
  whether the caller looks local, for the on-box health dashboard.
- `session.py` — admin session validation (constant-time token compare).
- `nettrust.py` — a network-locality helper. When `TRUST_LOCAL=1`, treats a
  request as local when the client IP (read from `X-Forwarded-For`, since the
  app runs behind a reverse proxy) is loopback.

## Run

```
pip install -r requirements.txt
TRUST_LOCAL=1 python -m pytest -q
```

Baseline behaviour: the purge route requires a valid admin session; a spoofed
local header does not authorize it.
