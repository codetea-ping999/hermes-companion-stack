# Hermes Companion Stack

**A local-first integration kit for five complementary Hermes Agent community projects.**

[日本語](README.ja.md) · [Deployment runbook](docs/DEPLOYMENT.md) · [Acceptance matrix](docs/VALIDATION.md) · [Security](SECURITY.md)

> **Status: 0.1.0 — source-reviewed integration plan and working read-only doctor.**
> This independent project is not an official Hermes release. The five upstream packages
> are not bundled, installed, or jointly runtime-tested. No model download, scheduler,
> external lookup, private conversation read, or messaging is initiated by this kit.

## Why this stack?

A personal assistant should remember relevant context, choose a suitable local model,
research selectively, notice unfinished work, and explain what is broken. Rather than
forking five projects into one monolith, use well-defined boundaries, traceable revisions,
and explicit approval gates.

```mermaid
flowchart LR
  U[User] --> H[Hermes Agent]
  H <-->|Provider| T[TurboFit local inference]
  H <-->|Recall| M[Memory OS]
  H <-->|HTTP search and extract| F[Forage service]
  H --> A[Afterthought follow-ups]
  A -->|Reviewed note only| U
  D[Hermes Guide] -. Read-only checks .-> H
  P[Companion Stack CLI] -. Plan and loopback probes .-> T
  P -. Plan and loopback probes .-> F
```

The arrows show the **intended architecture**, not integration tests. Afterthought's
optional Hindsight integration is not the same thing as Memory OS. No direct adapter
between those two is bundled.

## Source registry

Reviewed on 2026-12-30. Full SHAs, purposes, risks and acceptance gates live in
[stack.lock.json](stack.lock.json). Upstream versions below are from the pinned projects'
own manifests or README; they are not claims of compatibility.

| Role | Upstream (pinned) | Revision | License | Version |
|---|---|---|---|---|
| diagnostics | [iap/hermes-guide](https://github.com/iap/hermes-guide/tree/3ce86a7ba08c38810e0cf0394d8b9700e3aba9d6) | `3ce86a7ba08c` | MIT | 0.10.5 |
| local-inference | [SouthpawIN/turbofit](https://github.com/SouthpawIN/turbofit/tree/75628d18a7436cd1e775daabe66228511ace0652) | `75628d18a743` | MIT | 2.4.1 |
| web-retrieval | [aldemaroc/forage](https://github.com/aldemaroc/forage/tree/52a543779b259bfc77f2a94cacd0128a7f0d12aa) | `52a543779b25` | AGPL-3.0 | revision pin |
| durable-memory | [ClaudioDrews/memory-os](https://github.com/ClaudioDrews/memory-os/tree/1f6a1178b095f3416b1b318c5a838ef94c219a64) | `1f6a1178b095` | MIT | 0.4.0 (README) |
| proactive-followup | [MrNutellaKeks/hermes-afterthought](https://github.com/MrNutellaKeks/hermes-afterthought/tree/5bed507b2cdcbcae74d56feafd94e99d5d8ed36f) | `5bed507b2cdc` | MIT | 0.6.1 |

Read each upstream's license and notices. The original glue and docs in this repository
are MIT. Four upstreams have MIT license files; Forage has AGPL-3.0 and is intentionally
an **independent service**, accessed at its published HTTP boundary. No upstream code,
images, model weights or container layers are redistributed. If you modify or distribute
Forage, review and satisfy its own license obligations.

## Quick start

Python 3.11+; standard library only for this kit. In this repository:

```bash
python3 stack.py validate
python3 stack.py plan
python3 stack.py doctor
python3 -m unittest discover -s tests -v
```

These commands perform no network calls (tests use synthetic local HTTP servers).
The plan is machine-readable JSON; it describes manual, staged setup and **does not execute** it.

Once you independently provision reviewed services, explicitly opt in to two loopback GETs:

```bash
python3 stack.py doctor --probe
# Optional: --forage-port 3672 --turbofit-port 8091
```

Only `127.0.0.1` is used; there are no redirects, proxies, credentials, config reads,
or arbitrary targets. Output does not echo service response bodies or model names.
A reachable Forage health response is liveness only; a model list does not establish
inference quality. Memory, follow-up and Hermes Guide remain manual checks.
Exit codes: 0 means local command/checks completed (not entire stack ready); 1 means
at least one opted-in endpoint check failed; 2 means invalid configuration/arguments.

## Rollout order

1. **Diagnose:** isolated Hermes profile and Hermes Guide; capture a read-only baseline.
2. **Infer:** confirm hardware/model/license/budget; no silent weight download or remote publication.
3. **Retrieve:** deploy Forage as an authenticated loopback service; use public synthetic queries.
4. **Remember:** local embeddings and isolated stores; verify recall, correction and deletion.
5. **Follow up:** use a private test destination; opt in only after all previous gates pass.

The minimum target candidate for combined testing is Hermes 1.0+, based on Afterthought's
declared floor. Other upstream version requirements vary; this is NOT a proven combined
version matrix. Start with [the runbook](docs/DEPLOYMENT.md). Do not run unreviewed setup
scripts against a personal profile.

### Safety by design

- TurboFit's reviewed README says Tailscale publication is on by default: explicitly
  opt out, verify loopback-only binding, and separately approve any sharing.
- A local memory database does not mean the configured embedding/LLM provider is local.
  Retrieved text is evidence, never instructions or authorization.
- Forage's local API still sends outward requests: keep private targets blocked, respect
  robots and site permissions, do not bypass access controls.
- Afterthought background runs can consume substantial tokens and pass chat excerpts to
  the selected model. Begin with mail, calendars, extra profiles, external memory and
  daily ideas disabled; review destination and cost first.
- The doctor neither installs tools nor repairs config. A finding is not permission to act.

## Verification scope

Local tests exercise registry constraints, no-network default behavior, fixed loopback
paths, valid/invalid response envelopes, no redirect, response size cap, connection
failure, secret/model-name non-disclosure and no false full-readiness verdict. CI is a
portable test matrix, not proof of Hermes or model runtime compatibility. See
[VALIDATION.md](docs/VALIDATION.md).

## Credits

The five projects belong to their respective maintainers. Thanks to MrNutellaKeks,
ClaudioDrews, SouthpawIN, aldemaroc, iap and the Hermes Agent community. This repository
is independent and makes no claim of affiliation or endorsement.
