# Acceptance matrix

## Verified in this repository

Local acceptance, M1 Max macOS, 2026-12-30: **21/21 tests passed on Python 3.12.12 and 21/21 on Python 3.15.3**, including the actual CLI entry points and synthetic loopback services. CI matrix is separate.

- All five upstream repositories and their root license files were inspected via GitHub
  at the exact revisions recorded in the source registry on 2026-12-30.
- Python CLI validates required registry records, approved repository identifiers, full
  commit SHAs, licenses and its two fixed probe definitions. It produces a plan without
  making writes or executing commands.
- A test server bound to loopback supplies synthetic response envelopes; tests cover
  liveness, list presence, malformed and oversized data, redirects, wrong service,
  non-JSON, bad ports, connection failure and payload non-disclosure.
- Doctor tests assert that successful endpoints do not imply full stack readiness.

## Not yet verified

| Component | Acceptance evidence required | Current state |
|---|---|---|
| Hermes Guide | plugin load in isolated Hermes, JSON scopes, no config mutation, negative controls | Source reviewed only |
| TurboFit | compatible runtime/model, exact artifact provenance, completion, pressure/recovery and no tailnet publication | Source reviewed only |
| Forage | pinned deployment, auth, loopback bind, allowed/denied targets, public search/extract | Source reviewed; synthetic health check tested |
| Memory OS | installer isolated; persistent recall, correction, deletion and privacy boundaries, restart | Source reviewed only |
| Afterthought | synthetic promise, source verification, one scoped note, mute/pause, no unauthorized tool writes | Source reviewed only |
| All five together | repeatable isolated session-to-follow-up cycle; costs, failure recovery and clean rollback | Not run |

Successful CI is about this repository's CLI and tests, not upstream compatibility.
Do not publish performance numbers from upstream as locally reproduced results.
