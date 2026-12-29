# Trust-boundary worksheet

Start with the owner's intended policy; report **what the system enforces** separately. A private repository reduces the number of readers but does not prevent a collaborator or compromised account from triggering permitted workflows. Review both source-controlled configuration and live provider settings.

| Boundary | Question | Evidence to request | Common failure |
| --- | --- | --- | --- |
| Read | Who can read code/history, logs, artifacts, plans and packages? | visibility; collaborators/teams/apps; Actions permissions; release assets | old logs become public on visibility change |
| Execute | Which identities and events can run PR code, reusable workflows, manual dispatch, scheduled jobs? | workflow triggers; Actions event/actor policy; runner placement; fork approval rules | same-repo PR executes before merge; private-network runner |
| Integrate | Can a contributor bypass PR, checks, reviews or required signatures? | default-branch rulesets; bypass actors; status checks tied to SHA/source | ruleset in evaluate/disabled mode; admin bypass |
| Credentials | Which jobs receive repo/org/environment secrets, write tokens, OIDC, caches or cloud identity? | settings **metadata**; YAML job permissions; environment rules; cloud trust conditions | workflow modified on unreviewed branch still gets repository secret |
| Publish | Who can create **new** tags, move/delete tags, modify release assets or publish packages? | tag rulesets; release and package permissions; workflow triggers | release tag points to unreviewed commit |
| Deploy | Which artifact, SHA and identity reach production? Who approves? | workflow chain; environment reviewers; cloud trust; deployment logs | publish success mistaken for deploy authorization |

Trace a single path for each privileged outcome: *actor/event → reference/commit → workflow/code → runner → credential → destination*. A control on one edge cannot be silently assumed to protect another.

## Invariant checks

- Can an actor with write access create a branch, change a workflow there, then manually dispatch it or open a same-repository PR with secrets? Repository secrets are not automatically gated by `main` rules. Examine event rules, `workflow_dispatch`, job conditions, and secret scopes. [1Password technical analysis](https://1password.com/blog/security-incident-technical-analysis-nov-2026).
- Can anyone create a release-matching tag at an arbitrary SHA? A branch rule does not govern tags. Check who may **create** matching tags, not just update existing ones; protect the release identity and require a reviewed main-branch SHA. Immutable releases only protect already-published releases. [GitHub immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases).
- Does `pull_request_target` execute PR-head code or consume untrusted data as shell input? Does `workflow_run` execute a downloaded artifact? Both need explicit trust separation; `pull_request_target` itself is not automatically unsafe when it runs base-branch code only. [GitHub guidance](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target).
- Are self-hosted runners persistent or reachable from untrusted PR code? GitHub warns against using self-hosted runners for public repositories with open contributions. [GitHub secure use](https://docs.github.com/en/actions/reference/security/secure-use).
- Are cloud credentials temporary, scoped to the particular repository and protected environment/ref, and unavailable to unreviewed code? Verify provider-side trust rules as well as workflow YAML. [GitHub OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect).

Record an unavailable API response (403/404) as **unknown**, not absent. If security policies block safe validation, list the exact setting/permission still requiring an owner to check.
