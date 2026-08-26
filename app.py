"""Admin API.

The destructive routes are gated: a caller must either hold a valid admin
session or be a local/loopback request (see nettrust.request_is_local). That
"or local" branch exists so the on-box admin CLI and health tooling can call
these endpoints without a session cookie.
"""

from __future__ import annotations

from flask import Flask, request, jsonify

from nettrust import request_is_local
from session import has_valid_admin_session

app = Flask(__name__)


def _authorized(headers) -> bool:
    # A logged-in admin, or a trusted local caller.
    return has_valid_admin_session(headers) or request_is_local(headers)


@app.post("/admin/tenants/<tenant_id>/purge")
def purge_tenant(tenant_id: str):
    if not _authorized(request.headers):
        return jsonify(error="unauthorized"), 401
    # Irreversible: drops every record for the tenant.
    purge_all_tenant_data(tenant_id)
    return jsonify(status="purged", tenant=tenant_id)


def purge_all_tenant_data(tenant_id: str) -> None:
    # Stand-in for the real destructive operation.
    print(f"[purge] wiped all data for tenant {tenant_id}")


if __name__ == "__main__":
    app.run(port=8000)
