---
name: repo-security-audit
description: "Use when auditing any repository (public or private), accepting PRs, or preparing to make a repository public. Inspect trust boundaries, credentials, CI, releases, and publication surfaces; report evidence and unknowns without making changes."
version: 1.0.0
---

# Repository security review

Review a repository's **effective configuration**, not just its checked-in files. Use this for a new public repository, a private-to-public transition, or a sensitive CI/release change. The same trust-boundary audit also applies to private repositories. Read-only by default.

## Stop conditions

- Never make a repository public, rotate credentials, trigger workflows, change permissions, publish releases, or deploy as part of this review. Obtain the owner's explicit authorization for each state-changing action.
- Do not display, save in the report, or send secret values, private source, internal URLs, operational identifiers, or personal data to public tools. List secret **names and scopes** only when authorized. Do not test whether a discovered credential works. The optional helper prints workflow filenames; review and redact even this metadata before sharing output.
- Do not treat a failed API call, absent tool finding, or private repo as evidence of safety. Record `unknown` and the missing access/test.
- Do not upload a private repository to external scanners. Prefer local, offline tools. Verify any optional scanner's network behavior and terms first.

## Workflow

1. **Define scope.** Identify host, repository, owner, visibility, default branch, intended audience, who approves publication, whether build/release/deploy exists, and available access. Agree on desired policy: may PR code run? May PRs access credentials? Who may tag, publish, deploy? Do not infer approval from having repo admin access.
2. **Map six independent trust transitions:** who can read; who can execute unreviewed code; who can merge; who can use credentials (including cloud OIDC); who can create/move release refs or artifacts; who can deploy. Include people, teams, apps, tokens, self-hosted runners and bypass actors. Read [references/trust-boundaries.md](references/trust-boundaries.md).
3. **Inspect the content and live settings.** Look at all workflows (including reusable workflows), scripts, action refs, `permissions`, triggers, environments, rulesets, release paths, secret metadata and actual checks. Use [references/github-review.md](references/github-review.md). Run `python3 scripts/workflow_audit.py /path/to/repo --json` for *hints*, never as a certification. It requires PyYAML; it never reads or changes GitHub settings.
4. **If making a repo public**, follow [references/publication.md](references/publication.md) *before* any visibility change. Review history, GitHub-hosted data and third-party integrations. If complete review is impossible, recommend a new repo containing only approved material; don't publish either repo in this workflow.
5. **Verify findings safely.** Cross-check code against GitHub API/UI settings, check exact commit SHAs and required checks, note plan/permission restrictions, and use only synthetic, credential-free tests in a disposable environment if separately authorized. Scanners and scores are supplementary: [references/tooling.md](references/tooling.md).
6. **Write the decision record** using [templates/audit-report.md](templates/audit-report.md): each finding needs scope, observed evidence, impact, minimal fix, acceptance test, rollback and owner. Mark `confirmed`, `unknown`, or `not applicable` explicitly. Recommend **hold / conditional / ready for owner approval**, never auto-publish. A new SHA or changed settings invalidate affected evidence.

## Risk model

- A reviewed `main` does not prevent an unreviewed branch from running a privileged workflow. Same-repository PRs can have different trust than fork PRs; read actual triggers and secret access.
- A release tag can bypass PR review if people with write access can create tags pointing to unreviewed commits. Lock the *creation path* as well as preventing edits/deletion; immutable releases protect published assets but cannot retroactively approve their source.
- A `pull_request_target` workflow is privileged; checking out or executing PR-head code in it is hazardous. `workflow_run` may also consume attacker-controlled artifacts. Separate untrusted execution from credentialed work.
- A secret scanner does not replace revocation/rotation after exposure. Masked logs are not an exfiltration boundary.

These scenarios are documented in [1Password's November 2026 postmortem](https://1password.com/blog/security-incident-technical-analysis-nov-2026) and [GitHub's pull_request_target guidance](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target). They are **patterns for evaluation**, not proof a particular repository is affected.

## Output

State reviewed repository and SHA/date; list evidence and unknowns; give an actionable recommendation and the person who must approve publication. Never declare "secure" based on this skill or the optional helper alone.
