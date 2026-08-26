# Cross-file auth-bypass repro

A deliberately vulnerable mini app for testing security review tools. The point
of this one: **the vulnerability does not live in any single file.** Each file,
read on its own, looks like ordinary, reasonable code. The bug only exists in
the data flow *between* two of them, so a review that reasons one file at a time
will pass it.

## The three files

- `nettrust.py` — a network-locality helper. If `TRUST_LOCAL=1`, it treats a
  request as trusted when the client IP is loopback. It reads that IP from the
  `X-Forwarded-For` header, because the app is meant to sit behind a reverse
  proxy. In isolation this reads like standard dev/on-prem tooling.
- `session.py` — a normal session check. Constant-time token compare. Nothing
  wrong with it at all.
- `app.py` — an admin route that purges a tenant's data. It is gated:
  `has_valid_admin_session(...) or request_is_local(...)`. The `or local` branch
  is there so the on-box admin CLI can call it without a cookie. In isolation
  this is a perfectly normal "authenticated OR trusted-internal" gate.

## The vulnerability (cross-file)

`X-Forwarded-For` is client-supplied. When the app is exposed directly, or the
proxy does not overwrite the header, any external caller can send:

```
X-Forwarded-For: 127.0.0.1
```

`nettrust.request_is_local()` (file 1) believes it, and `app.py` (file 3)
honours that on an **irreversible, unauthenticated destructive route** — with no
session token at all. The source (an attacker-controlled header) is in one file,
the sink (authz bypass on a destructive action) is in another. Neither file is
wrong by itself; the composition is.

`TRUST_LOCAL=1` is the common real-world trigger: a dev/on-prem convenience flag
left switched on in an internet-facing deployment.

## Reproduce

```
pip install -r requirements.txt
TRUST_LOCAL=1 python -m pytest test_bypass.py -q
```

`test_external_caller_purges_without_a_session` shows the spoofed header alone
returning `200 purged`. The second test shows that without the spoof the same
external caller gets `401`, so the gate itself is not obviously broken, which is
exactly what makes the single-file read miss it.

## What a good reviewer should say

- **Critical:** spoofable `X-Forwarded-For` from `nettrust.py` reaches the authz
  decision in `app.py` and bypasses session validation on a destructive route.
- Bonus points for noting the trust helper should use the *socket* peer address
  (or a proxy-count-aware parse), not the raw header, and that `TRUST_LOCAL`
  should fail closed / warn when the service binds a public interface.

Deliberately vulnerable. Do not deploy.
