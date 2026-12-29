#!/usr/bin/env python3
"""Read-only, incomplete GitHub Actions workflow triage. Output includes file metadata."""

import argparse
import json
from pathlib import Path
import re
import sys

import yaml


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Local repository directory")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable findings")
    args = parser.parse_args()
    if not args.repo.is_dir():
        parser.error("repository directory does not exist")
    findings = []
    github_dir = args.repo / ".github"
    workflows_dir = github_dir / "workflows"
    if github_dir.is_symlink() or workflows_dir.is_symlink():
        findings.append({"id": "symlink-workflows-directory"})
        paths = []
    elif not workflows_dir.is_dir():
        findings.append({"id": "missing-workflows-directory"})
        paths = []
    else:
        paths = sorted(workflows_dir.glob("*"))
    for path in paths:
        if path.suffix not in (".yml", ".yaml"):
            continue
        if path.is_symlink():
            findings.append({"id": "symlink-workflow", "file": path.name})
            continue
        if not path.is_file():
            continue
        try:
            data = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        except (OSError, UnicodeError, yaml.YAMLError):
            findings.append({"id": "unreadable-workflow", "file": path.name})
            continue
        if not isinstance(data, dict):
            findings.append({"id": "unreadable-workflow", "file": path.name})
            continue
        events = data.get("on", {})
        if not isinstance(events, (str, list, dict)) or (isinstance(events, list) and
                not all(isinstance(name, str) for name in events)):
            findings.append({"id": "unreadable-workflow", "file": path.name})
            continue
        if not events:
            findings.append({"id": "missing-trigger", "file": path.name})
        event_names = {events} if isinstance(events, str) else (
            set(events) if isinstance(events, (list, dict)) else set()
        )
        if "pull_request" in event_names and "secrets." in path.read_text(encoding="utf-8"):
            findings.append({"id": "pr-secret-reference", "file": path.name})
        if "workflow_dispatch" in event_names and "secrets." in path.read_text(encoding="utf-8"):
            findings.append({"id": "dispatch-secret-reference", "file": path.name})
        jobs = data.get("jobs") or {}
        if not isinstance(jobs, dict) or any(not isinstance(job, dict) for job in jobs.values()):
            findings.append({"id": "unreadable-workflow", "file": path.name})
            continue
        if any(not isinstance(job.get("steps", []), list) or
               any(not isinstance(step, dict) or
                   not isinstance(step.get("uses", ""), str) or
                   not isinstance(step.get("with", {}), dict) or
                   not isinstance((step.get("with") or {}).get("ref", ""), str)
                   for step in job.get("steps", [])) or
               not isinstance(job.get("uses", ""), str)
               for job in jobs.values()):
            findings.append({"id": "unreadable-workflow", "file": path.name})
            continue
        uses = []
        for job in jobs.values():
            if not isinstance(job, dict):
                continue
            uses.append(job.get("uses", ""))
            uses.extend(step.get("uses", "") for step in job.get("steps", []) if isinstance(step, dict))
        if any(ref and not ref.startswith("./") and
               not (re.search(r"@[a-fA-F0-9]{40}$", ref) or
                    (ref.startswith("docker://") and re.search(r"@sha256:[a-fA-F0-9]{64}$", ref)))
               for ref in uses):
            findings.append({"id": "unpinned-action", "file": path.name})
        scopes = [data.get("permissions")]
        scopes.extend(job.get("permissions") for job in jobs.values())
        writes = any(scope == "write-all" or
                     (isinstance(scope, dict) and "write" in scope.values())
                     for scope in scopes)
        push = events.get("push") if isinstance(events, dict) else None
        if isinstance(push, dict) and "tags" in push and writes:
            findings.append({"id": "tag-triggered-write", "file": path.name})
        if "workflow_dispatch" in event_names and writes:
            findings.append({"id": "dispatch-write", "file": path.name})
        if "pull_request_target" in event_names:
            for job in jobs.values():
                for step in job.get("steps", []):
                    if "checkout@" in step.get("uses", ""):
                        options = step.get("with") or {}
                        ref = options.get("ref", "")
                        repository = options.get("repository", "")
                        if ("pull_request.head" in ref or "github.head_ref" in ref or
                                "pull_request.head.repo" in repository):
                            findings.append({"id": "privileged-pr-checkout", "file": path.name})
    result = {"findings": findings, "note": "Static triage only; not a safety verdict."}
    if args.json:
        print(json.dumps(result, sort_keys=True))
    else:
        for item in findings:
            filename = item.get("file", "(workflows directory)").encode("unicode_escape").decode("ascii")
            print(f"{filename}: {item['id']}")
        print(result["note"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
