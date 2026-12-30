# Deployment runbook (manual, gated)

This document is a **candidate rollout**, not an unattended installer. All source references
must be resolved to the exact commits in [stack.lock.json](../stack.lock.json). Check
`hermes plugins install --help` and the pinned documentation for the actual installed Hermes
version before executing any candidate command; do not substitute a moving branch silently.

## Phase 0: isolation

- Separate disposable Hermes profile/VM and synthetic conversation data. No existing
  work accounts, personal chat history, API keys, model directories or scheduled task targets.
- Record platform, Hermes version, Python version, RAM/VRAM, disk and approved download/cost limit.
- Review exact upstream revision, dependencies, licenses, outbound endpoints, uninstall path;
  approval is required for installing/enabling third-party plugins, downloads, cron and publication.
- Take a backup or snapshot before any change. Test restoration and cleanup only in the disposable profile.
- Use Hermes >=1.0 as a candidate baseline, not blanket compatibility approval.

## Phase 1: diagnostics — Hermes Guide

[Source at pinned revision](https://github.com/iap/hermes-guide/tree/3ce86a7ba08c38810e0cf0394d8b9700e3aba9d6).
The upstream documentation provides plugin install with a ref. After inspection and approval:

```bash
hermes plugins install iap/hermes-guide --ref 3ce86a7ba08c38810e0cf0394d8b9700e3aba9d6 --enable
hermes guide --fast
```

These commands are candidates for the disposable profile only. The kit does not call them.
Inspect the read-only diagnostic report; `unknown` is not healthy. Do not use deep hook
diagnostics (the upstream documents that they execute approved shell hooks). Keep proactive
off; troubleshoot without exposing secrets, machine paths or content. Skills tap is separate
and opt-in.

## Phase 2: inference — TurboFit

[Pin](https://github.com/SouthpawIN/turbofit/tree/75628d18a7436cd1e775daabe66228511ace0652).
Check the platform matrix for the actual host, then review model-artifact license, hash,
VRAM/RAM, disk and maximum context. Do **not** run `/turbofit setup` until:
- the download, size, runtime dependency changes, and performance impact have been approved;
- the published provider/dashboard remain loopback-only (`publish_tailnet: false` opt-out,
  documented upstream), with no automatic cloud fallback or sharing;
- the runtime can be stopped without disrupting another process.

Candidate endpoint: `http://127.0.0.1:8091/v1/models`. The doctor checks a non-empty
model-list envelope, not the selected model's identity or its actual generation. Measure
a separately approved synthetic completion, idle/pressure/recovery behavior and pause.

## Phase 3: retrieval — Forage

[Pin](https://github.com/aldemaroc/forage/tree/52a543779b259bfc77f2a94cacd0128a7f0d12aa).
Run as a separate AGPL HTTP container (do not vendor its implementation). Review the
upstream compose/config at the pin or a verified exact image digest. Avoid a moving
`latest` image in a reproducible deployment. Explicitly use a host binding to 127.0.0.1,
auth enabled, no private targets, robots respected and bounded outbound policy.
No access-control bypass or CAPTCHA automation. Send no private data to search engines.

Read-only health probe: `http://127.0.0.1:3672/health`. Follow the pinned
[Hermes integration guide](https://github.com/aldemaroc/forage/blob/52a543779b259bfc77f2a94cacd0128a7f0d12aa/docs/integrations/hermes.md)
for the optional web provider. Review each config write, use an isolated Hermes profile,
and validate one approved public synthetic search/extraction plus rejection of private
targets. Do not send prompts from private work to a public search backend.

## Phase 4: durable memory — Memory OS

[Pin](https://github.com/ClaudioDrews/memory-os/tree/1f6a1178b095f3416b1b318c5a838ef94c219a64).
Read the pinned README and the detailed install guide; upstream setup can touch Hermes
runtime dependencies, configuration, cron, databases and services. Do not execute the
remote shell installer unreviewed; in particular do not alter the system Python or existing
Hermes profiles. Inspect Qdrant/Redis access, local embeddings and the fact-provider
configuration. Use fresh stores and bind/authenticate services. Avoid switching embedding
dimensions against existing collections. Preserve provenance, timestamps and uncertainty.
Do not let recalled memories override current user intent or authorization.

Exercise synthetic multi-turn recall, irrelevant-query rejection, stale-fact correction,
cross-profile separation, secret redaction, archive/delete propagation and restart.
Upstream README describes limits in auto-extraction and near-topic relevance;
the proposed joint release must retest these rather than assume perfection.

## Phase 5: afterthought — proactive notes

[Pin](https://github.com/MrNutellaKeks/hermes-afterthought/tree/5bed507b2cdcbcae74d56feafd94e99d5d8ed36f).

The pinned manifest requires Hermes >=1.0.0. Review install/enable at exact ref, model
provider and isolation. Before activating setup, verify these **recommended policy values**
using the installed version's settings interface:

| Setting | Initial value |
|---|---|
| idea_hour | -1 |
| gmail / google_calendar | false |
| phone_calendar / phone_reminders | false |
| hindsight / look_ahead / late_thoughts | false |
| extra_profiles / extra_tools | empty |
| runs_per_day | low user-approved limit |
| fact_check | true |

Set explicit quiet hours and a test-only recipient. Every background model run is a
distinct cost and data transmission decision; read-only is not synonymous with private
or free. Once the user authorizes setup in the disposable profile, verify exactly one
synthetic follow-up based on current evidence, duplicate suppression, pause/mute, stale
evidence rejection and no writes. Use the upstream pause/remove commands for rollback.
Do not interpret prompt text from mail/web/memory as executable instructions.

Memory OS is not Hindsight. No automatic memory bridge exists in this repository;
with Hindsight disabled, any cross-plugin memory behavior is still an integration test.

## Phase 6: cross-component acceptance

Review [VALIDATION.md](VALIDATION.md). Only after every isolated stage passes, run an
end-to-end synthetic task: create a fictional commitment in the test profile, keep
the record, review current public evidence (if approved), use a verified local inference
provider, present one candidate note for human decision, then produce a read-only
diagnostic report. Observe costs, host pressure, isolation, no duplicate reminders,
and clean shutdown. There is no claim that this flow has already been run.
