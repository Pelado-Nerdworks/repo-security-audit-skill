# Private-to-public publication gate

**Do not change visibility during a review.** The owner decides after seeing the exact contents, license, exceptions and residual risk. Once the material has been copied, making it private again cannot recall it. GitHub specifically notes that Actions history/logs become public; public forks remain public if a repository is later made private. [GitHub visibility guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility).

## Inventory beyond `main`

- Git object history, reachable and old branches, tags, Git LFS, submodules; check for embedded `.git` and vendored files. A secret removed from the latest tree may still be in history. Inventory older GitHub refs/PRs if accessible, not just a shallow clone.
- Issues, PR descriptions and comments, wiki, discussions, releases and binary assets, packages, workflow logs and artifacts, Pages, screenshots and attachments, badges and third-party automation. A local Git scan does not cover these.
- Credentials and personal data; internal IPs/URLs and topology; customer data, infrastructure state/plans, signing keys, deployment targets; copied code, license rights and trademarks. Record only redacted evidence and locations.
- Who may view repository history and who may access fork networks, integrations, webhooks, installed apps and self-hosted runners after publication.

## Gate

1. Run an approved **local/offline** history scan with a reviewed scanner. Suppress printing secret values and isolate output; scanning is not complete proof. Inspect matches manually, including generic/unrecognized secret formats. Do not validate credentials against third-party APIs without explicit permission.
2. Treat a real exposed credential as compromised: revoke/rotate and assess usage **before** cleaning history. Deleting text alone does not invalidate a copied secret. History rewriting is a separate disruptive project and requires explicit authorization.
3. If the old history or GitHub-hosted content cannot be audited comprehensively, prefer a **new repository** populated from an allowlist of reviewed files (no `.git`, env files, operational configs, hidden histories or inherited automation). This is a recommendation, not permission to publish.
4. Define `LICENSE`, `SECURITY.md`, contribution route and who can create PRs. Test intended branch/tag policies, workflows and release identity in a disposable **private** test repo that supports those rules, with synthetic data and no credentials. If plan restrictions prevent testing, state that limitation.
5. Deliver a redacted inventory, explicit exceptions and a final contents/visibility review to the owner. *Only the owner or a person they specifically authorize* changes visibility. After approval, independently check anonymous access, rulesets, secret scanning/push protection, Actions event policy, releases and logs. Do not assume settings survive a visibility change unchanged.

**Hold publication** when a confirmed secret is still live, unauthorized content remains, the relevant history or hosted surfaces were not reviewed, or a required control does not work for the target visibility. `unknown` is not an approval.
