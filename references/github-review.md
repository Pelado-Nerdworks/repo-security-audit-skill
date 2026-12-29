# GitHub review: read-only evidence

Use an authenticated account with permission to inspect settings; never assume lack of permission means lack of a control. Validate repository name and intended owner before querying. Commands below read only. Do not copy API responses into a public report without reviewing identifiers and URLs.

```sh
gh auth status
gh repo view OWNER/REPO --json nameWithOwner,isPrivate,defaultBranchRef,url
# Clone only when authorized; do not run project scripts or package install hooks.
# Inside an authorized local clone:
git rev-parse HEAD
git branch -a
git tag -l
python3 scripts/workflow_audit.py /path/to/clone --json
```

For GitHub settings, use documented REST endpoints and inspect a **minimal subset** of response fields, not raw dumps. Repo-level API calls with `gh api`:

```sh
gh api repos/OWNER/REPO/rulesets --jq '.[] | {name,enforcement,target}'
gh api repos/OWNER/REPO/branches/MAIN/protection --jq '{required_status_checks,required_pull_request_reviews,enforce_admins}'
gh api repos/OWNER/REPO/actions/permissions --jq '{enabled,allowed_actions,sha_pinning_required}'
gh api repos/OWNER/REPO/actions/permissions/workflow --jq '{default_workflow_permissions,can_approve_pull_request_reviews}'
gh api repos/OWNER/REPO/actions/secrets --jq '.secrets | map(.name)'
gh api repos/OWNER/REPO/environments --jq '.environments | map({name,protection_rules,deployment_branch_policy})'
```

For a specific ruleset, read its ID from the first response and inspect `/repos/OWNER/REPO/rulesets/ID` (includes detailed rules, conditions and bypass actors); the list view alone is not sufficient. Review organization rulesets and secrets separately if applicable. The token's scope and plan can deny these endpoints; report which query failed, without interpreting the response as an empty list.

## Source-controlled checks

- Walk *every* `.github/workflows/*.yml` and `.yaml`, reusable workflow calls and local/composite actions. List `on`, job-level and root `permissions`, `environment`, `if`, `uses` refs, `secrets`, checkout refs, artifact/cache sharing, and self-hosted `runs-on` labels. Review scripts run through Makefiles and package manifests too.
- Check `push` to tags, manual dispatch, `workflow_run`, `issue_comment`, `pull_request_target`, scheduled jobs and PRs from the **same** repo. Different triggers have different privileges.
- A workflow file may be trusted on `main` but another branch's modification or input may still be executed. Test the intended policy against actor/event/ref, not just default-branch protection.
- Review tag-create and tag-update restrictions; a `v*` workflow plus `contents: write` is a *review prompt*, not proof that a release bypass exists. Verify effective tag rulesets and publishing provenance.
- Inspect releases and packages independently: the ability to upload or replace an asset may differ from tag rules. Consider immutable releases where compatible, and verify attestations rather than just generating them.
- For dependencies, inventory lockfiles, third-party actions and their owners, full SHA pins or workflow dependency lockfiles where available; never run `curl | sh` during an audit.

The optional local helper is narrow: it flags selected YAML patterns and **never** checks remote rulesets, runner isolation, live secret scopes, branch origin, cloud trust, or all possible injection paths. No findings ≠ no risk. Use `actionlint` and `zizmor` as additional local checks; see [tooling](tooling.md).

Sources: [GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), [Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use), [GitHub REST API](https://docs.github.com/en/rest), [immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases).
