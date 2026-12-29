# Repository security review

- Target (owner/repo or local path):
- Visibility now / intended:
- Review date and exact commit SHA:
- Reviewer and permissions available:
- Publication decision owner:
- Scope/exclusions:
- Intended policy for PR execution, secrets, tags, releases and deploys:

## Trust paths

1. Read → code, history, logs, artifacts: confirmed / unknown / N/A; evidence:
2. Run unreviewed code → event, actor, ref, runner: confirmed / unknown / N/A; evidence:
3. Merge → effective branch protections and bypass actors: confirmed / unknown / N/A; evidence:
4. Credential access → job, identity, secret scope, cloud trust: confirmed / unknown / N/A; evidence:
5. Publish → tag creation/mutation, assets and packages: confirmed / unknown / N/A; evidence:
6. Deploy → trusted SHA/artifact, approval, target: confirmed / unknown / N/A; evidence:

## Findings

For each finding:

- ID / severity / target boundary:
- State: confirmed / unknown / not applicable
- Evidence: exact file + line or URL/setting + date + commit SHA; redact values and private details
- Attack or failure path (conditions required):
- Impact and exposure:
- Minimal change; owner:
- Acceptance test (safe, repeatable; observed result vs expected):
- Rollback and residual risk:

## Publication inventory (if applicable)

- History/branches/tags/LFS: reviewed / unknown
- Issues/PRs/wiki/discussions/attachments: reviewed / unknown
- Actions logs/artifacts, releases/packages/Pages: reviewed / unknown
- Secrets/personally identifiable data/license/IP: reviewed / unknown
- Hosted integrations/runner exposure and rules at target visibility: reviewed / unknown

## Decision

**Hold / Conditional / Ready for owner approval** — rationale and required approval. Never mark ready when a critical boundary remains unknown or a live secret is exposed. No action is implied by this report.

### Evidence limitations

List APIs denied, offline tools not run, unavailable history, and untested cloud identity. If something was not tested, state it plainly.
