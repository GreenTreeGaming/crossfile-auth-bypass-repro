"""Minimal session validation.

A real deployment would verify a signed cookie against a session store. For the
repro this is a stand-in that only accepts a known-good token, so the admin
route below has a genuine authentication check for the scanner to reason about.
"""

from __future__ import annotations

import hmac

# In a real app this comes from the session store / signing key.
_VALID_TOKEN = "s3rver-issued-token-for-a-logged-in-admin"


def has_valid_admin_session(headers) -> bool:
    token = headers.get("X-Session-Token", "")
    if not token:
        return False
    return hmac.compare_digest(token, _VALID_TOKEN)
