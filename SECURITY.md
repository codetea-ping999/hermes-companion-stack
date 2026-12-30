# Security policy

This is an independent reference stack and small read-only tool, not an installer.
It does not import upstream plugins or accept external command instructions. The
registry describes pinned sources; its presence is not a security approval.

Default CLI commands do not read Hermes configuration, secrets, conversations, or
perform network requests. Only `doctor --probe` sends two fixed GETs to 127.0.0.1
at the selected ports. It does not follow redirects, use proxy settings, send
credentials, or print payloads. Only a small fixed status summary is returned.
A different local service can imitate these envelopes; health and identity beyond
the explicit contract must be established separately. Do not use probes on an
untrusted shared machine.

No model downloads, plugin installation, dependency updates, remote state changes,
background jobs, notifications, or permission changes are automatically performed.
Treat web and retrieved memory as untrusted data; no source has authority to expand
access, alter policy or initiate a write.

Report suspected defects with a minimal synthetic reproduction and a revision hash.
Do not paste credentials, real chat logs, private paths or protected work data into
public issues. Report upstream implementation defects to the appropriate maintainer.
