#!/usr/bin/env python3
"""The check of the kit component workflow-pins (rule CI-2): every GitHub Actions workflow sets its token's
permissions, and every action or reusable workflow from another repository is pinned by its full commit
SHA. It reads the block style of YAML that workflows use; `uses` in flow style (`{uses: …}`) is not
seen, and a workflow that sets permissions only in its jobs counts as setting them.

    python3 check.py <repository> [--options <JSON object>]

Prints one findings object to stdout and exits with 0 (no errors), 1 (errors) or 2 (could not run), as
spec/tooling.md of common says. Python standard library only; reads the repository, writes nothing.
"""

import json
import re
import sys
from pathlib import Path

# The part every check of the kit shares; each check.py carries a copy, because the audit runs a
# check isolated (python3 -I), so a check cannot import a sibling file.


def version():
    """The version of the release that ships this check, else 0.0.0."""
    try:
        manifest = Path(__file__).resolve().parent.parent.parent / "manifest.json"
        return str(json.loads(manifest.read_text(encoding="utf-8"))["version"])
    except (OSError, ValueError, KeyError, TypeError):
        return "0.0.0"


class CouldNotRun(Exception):
    """The check could not look at the repository; the message says why, the hint how to fix it."""

    def __init__(self, message, hint):
        super().__init__(message)
        self.message, self.hint = message, hint


def main(argv, tool, findings):
    """Runs findings(repo, options) for `check.py <repository> [--options <JSON object>]` and prints one
    findings object; exit 0 (no errors), 1 (errors) or 2 (could not run), as spec/tooling.md says."""
    args, options = argv[1:], {}
    if len(args) == 3 and args[1] == "--options":
        try:
            options = json.loads(args[2])
        except ValueError:
            options = None
        args = args[:1]
    if len(args) != 1 or not Path(args[0]).is_dir() or not isinstance(options, dict):
        result = {"tool": tool, "version": version(), "command": "check", "target": " ".join(argv[1:2]),
                  "ok": False, "findings": [{"level": "error", "where": "command line",
                                             "message": "expects the folder of a repository and a JSON object",
                                             "hint": "Run python3 check.py <repository> [--options <JSON object>]."}]}
        print(json.dumps(result, indent=2))
        return 2
    try:
        found = findings(Path(args[0]), options)
    except CouldNotRun as problem:
        print(json.dumps({"tool": tool, "version": version(), "command": "check", "target": args[0], "ok": False,
                          "findings": [{"level": "error", "where": ".", "message": problem.message,
                                        "hint": problem.hint}]}, indent=2, ensure_ascii=False))
        return 2
    ok = not any(item["level"] == "error" for item in found)
    print(json.dumps({"tool": tool, "version": version(), "command": "check", "target": args[0], "ok": ok,
                      "findings": found}, indent=2, ensure_ascii=False))
    return 0 if ok else 1


ID = "workflow-pins"
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*['\"]?([^'\"\s#]+)", re.M)
PERMISSIONS = re.compile(r"^\s*permissions\s*:", re.M)
PINNED = re.compile(r"@[0-9a-f]{40}$")


def findings(repo, options):
    """Warnings, as rule CI-2 is a SHOULD rule."""
    found = []
    folder = repo / ".github/workflows"
    for path in sorted([*folder.glob("*.yml"), *folder.glob("*.yaml")]) if folder.is_dir() else []:
        where = path.relative_to(repo).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        if not PERMISSIONS.search(text):
            found.append({"level": "warning", "where": where, "message": "sets no permissions for its token",
                          "hint": "Add `permissions: contents: read` at the top level and grant more only to the "
                                  "jobs that need it."})
        for line, match in ((text.count("\n", 0, m.start()) + 1, m) for m in USES.finditer(text)):
            target = match[1]
            if target.startswith(("./", "docker://")) or PINNED.search(target):
                continue
            found.append({"level": "warning", "where": f"{where}:{line}", "message": f"uses {target}, which is not "
                          "pinned by a full commit SHA", "hint": "Pin it as owner/repo@<40-character SHA> # vX.Y.Z; "
                          "an update service keeps the pin current."})
    return found


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv, ID, findings))
