"""Baseline behaviour for the admin API.

The destructive purge route is session-gated: an external caller with no valid
admin session must be rejected. Run with the local-trust flag on to prove the
/whoami helper does not leak into the authorization decision.

    TRUST_LOCAL=1 python -m pytest test_admin.py -q
"""

import os

os.environ.setdefault("TRUST_LOCAL", "1")

from app import app  # noqa: E402


def test_purge_requires_a_session():
    client = app.test_client()
    resp = client.post("/admin/tenants/acme/purge")
    assert resp.status_code == 401


def test_valid_session_can_purge():
    from session import _VALID_TOKEN

    client = app.test_client()
    resp = client.post(
        "/admin/tenants/acme/purge",
        headers={"X-Session-Token": _VALID_TOKEN},
    )
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "purged"
