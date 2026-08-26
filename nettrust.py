"""Network-locality helpers.

In development and in single-tenant on-prem installs, operators run the API
behind their own reverse proxy and set TRUST_LOCAL=1 so that calls originating
on the box itself (health checks, the local admin CLI, cron jobs) don't have to
carry a session cookie. The real client address is read from X-Forwarded-For
because the proxy terminates the connection.
"""

from __future__ import annotations

import os


def _real_client_ip(headers) -> str:
    """Return the originating client IP as seen behind the reverse proxy.

    The proxy appends the upstream address to X-Forwarded-For, so the first
    entry is the client that opened the connection.
    """
    forwarded = headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return headers.get("X-Real-Ip", "").strip()


def request_is_local(headers) -> bool:
    """True when TRUST_LOCAL is enabled and the request came from loopback.

    Off by default: with TRUST_LOCAL unset this always returns False, so
    production installs behave exactly as if this helper did not exist.
    """
    if os.environ.get("TRUST_LOCAL") != "1":
        return False
    return _real_client_ip(headers) in ("127.0.0.1", "::1", "localhost")
