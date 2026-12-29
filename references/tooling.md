# Optional tools and what they cannot establish

Run external tools only against repositories you are authorized to inspect. Install from verified sources, pin or verify binaries, and avoid network-based scanning of private code. Keep reports private until reviewed and redact matches; some tools print raw credentials by default. No scanner can inspect all live provider settings.

- [actionlint](https://github.com/rhysd/actionlint): workflow syntax and expressions; not a policy audit.
- [zizmor](https://github.com/zizmorcore/zizmor): static CI security checks (injection, permissions, credential persistence, dependency refs); review findings for context.
- [Gitleaks](https://github.com/gitleaks/gitleaks): possible secrets in files and Git history. Its README currently says it is feature-complete and future releases will be security patches; consider maintained alternatives after evaluating them. Any hit may contain a real secret: don't paste raw output into reports.
- [TruffleHog](https://github.com/trufflesecurity/trufflehog): can find and *verify* credentials. Verification actively contacts service APIs; disable it unless the owner explicitly authorizes that action.
- [OpenSSF Scorecard](https://github.com/ossf/scorecard): automated supply-chain signals, useful to prioritize work, not proof that branch/tag rules prevent a specific path.
- [OSPS Baseline](https://baseline.openssf.org/faq.html): maintainer-oriented minimum-security checklist; complements Scorecard and manual review. It is not a certification of this audit.
- [GitHub dependency review](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review) and Dependabot: surface dependency additions and advisories, not a substitute for assessing whether release code is trusted.

Start with read-only local `scripts/workflow_audit.py` (PyYAML required); then compare its findings to `actionlint`/`zizmor`, the provider's **effective** configuration, and manual analysis. Avoid running the target repo's test suite on a workstation with secrets or network access unless the code is already trusted. Ephemeral test environments still need a deliberate threat model.

For the two synthetic demonstration cases, run:

```sh
python3 scripts/workflow_audit.py examples/unsafe-repo --json
python3 scripts/workflow_audit.py examples/clean-repo --json
python3 -m unittest discover -s tests -v
```

The clean synthetic case can return zero findings, which means *only* that none of this helper's limited heuristics fired. It does not mean the example or any real repository is safe to publish.
