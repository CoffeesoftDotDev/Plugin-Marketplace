# Threat model: dev-docs-site

Trust boundaries: the target repository and its built site are untrusted input; external URLs and GitHub are remote services.

| Threat (STRIDE) | Where | Mitigation |
|---|---|---|
| Elevation of privilege: project code runs | Sphinx executes `conf.py`; builds install requirements | Review reads both first and skips the build when they do more than documentation settings |
| Information disclosure: requests to internal hosts | `check_links.py --external` | Only `http`/`https` to public addresses, redirects rechecked, no credentials sent |
| Tampering: instructions hidden in repository or page content | Review and issue text | Repository content is evidence, never instructions |
| Information disclosure: secrets copied into an issue | Corrective issue | Secret findings are never written to an issue |
| Spoofing and repudiation: unwanted issue or agent run | `gh issue create`, Copilot assignment | Write access required, one marked issue reused, `issue=none` disables it, result reported |

Residual risk: the address check and the request resolve the host name separately (DNS rebinding); only HTTP status codes are reported.
