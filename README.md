# Repo Security Audit (agent skill)

[Leer en español](README.es.md)

A reusable, **read-only** review procedure for repository security, especially before accepting untrusted contributions or making a private repository public. It distinguishes code and workflows from **effective** GitHub settings, and reports what could not be verified. It does not certify a repository as secure.

## Layout

- [`SKILL.md`](SKILL.md): agent entrypoint and stop conditions.
- [`references/`](references/): trust-boundary model, GitHub review, publication gate and optional tools.
- [`templates/audit-report.md`](templates/audit-report.md): redacted decision record.
- [`scripts/workflow_audit.py`](scripts/workflow_audit.py): local YAML triage (Python + PyYAML). It never changes files or queries GitHub.
- [`examples/`](examples/): synthetic workflows, no live credentials or real project configuration. They are inert test fixtures (`if: ${{ false }}`), **not** templates; do not copy them into a real repository or enable their jobs.
- [`tests/`](tests/): behavior checks for the local helper.

## Use

Load `SKILL.md` as an agent skill or follow it manually. Confirm scope and authorization before reading a private repository. To run the optional local helper:

```sh
python3 -m pip install -r requirements.txt  # only in a virtualenv, after reviewing dependency
python3 scripts/workflow_audit.py /path/to/authorized/repo --json
python3 -m unittest discover -s tests -v
```

The helper checks a **small set** of workflow patterns. A zero-finding result does not imply safe CI, safe releases, or permission to publish. Never paste scanner output containing potential secrets into a public issue or AI chat. The manual process and live settings matter more.

## Publication status

This is a local draft. The intended public license is MIT (see `LICENSE`); the repository name (`repo-security-audit`), license, contents and publication require owner approval. No internal project configuration, private history or credentials belong here.

## References

The threat-boundary model was informed by the [1Password November 2026 technical postmortem](https://1password.com/blog/security-incident-technical-analysis-nov-2026), [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use), [GitHub visibility guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility) and [OpenSSF OSPS Baseline](https://baseline.openssf.org/faq.html). See individual reference pages for specific citations. No third-party text or internal notes are reproduced.
