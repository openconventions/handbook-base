#!/usr/bin/env python3
"""The check of the kit component deny-rules (rule SEC-1): the Claude Code settings of the repository deny
its file tools reading .env files and private keys. A warning names those four rules where they are
missing; a note lists every other rule of the settings of the component claude-settings in the same
release that the repository's settings lack, since apply never changes a settings file that exists, and
a repository with a .sops.yaml gets a warning when the rules against decrypting with sops or age are among
them.

    python3 check.py <repository> [--options <JSON object>]

Prints one findings object to stdout and exits with 0 (no errors), 1 (errors) or 2 (could not run), as
spec/tooling.md of common says. Python standard library only; reads the repository, writes nothing.
"""

import json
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


ID = "deny-rules"
REQUIRED = ("Read(**/.env)", "Read(**/.env.*)", "Read(**/*.pem)", "Read(**/*.key)")
KIT_SETTINGS = Path(__file__).resolve().parent.parent / "claude-settings" / "settings.json"
DECRYPTING = ("Bash(sops ", "Bash(* sops ", "Bash(age ", "Bash(* age ")


def kit_rules():
    """permissions.deny of the component claude-settings of the release that ships this check, or [] when
    the handbook leaves that component out."""
    try:
        deny = json.loads(KIT_SETTINGS.read_text(encoding="utf-8"))["permissions"]["deny"]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    return [rule for rule in deny if isinstance(rule, str)] if isinstance(deny, list) else []


def findings(repo, options):
    """Warnings: the deny rules help to follow SEC-1, but missing ones leak nothing by themselves."""
    try:
        settings = json.loads((repo / ".claude/settings.json").read_text(encoding="utf-8"))
    except OSError:
        return [{"level": "warning", "where": ".claude/settings.json", "message": "is missing",
                 "hint": "Run handbook.py apply, which copies the settings of the component claude-settings."}]
    except ValueError:
        return [{"level": "warning", "where": ".claude/settings.json", "message": "is no valid JSON",
                 "hint": "Correct .claude/settings.json."}]
    permissions = settings.get("permissions") if isinstance(settings, dict) else None
    deny = permissions.get("deny", []) if isinstance(permissions, dict) else None
    if not isinstance(deny, list):
        return [{"level": "warning", "where": ".claude/settings.json",
                 "message": "is no settings file with a list permissions.deny",
                 "hint": "Write permissions.deny as a list of rules, as the component claude-settings does."}]
    missing = [rule for rule in REQUIRED if rule not in deny]
    found = [{"level": "warning", "where": ".claude/settings.json", "message": "does not deny "
              + ", ".join(missing), "hint": "Add them to permissions.deny, each also as Edit(…)."}] if missing else []
    lacking = [rule for rule in kit_rules() if rule not in deny and rule not in missing]
    decrypting = [rule for rule in lacking if rule.startswith(DECRYPTING)]
    if decrypting and (repo / ".sops.yaml").is_file():
        found.append({"level": "warning", "where": ".claude/settings.json",
                      "message": "does not deny decrypting with sops or age, although the repository has a .sops.yaml: "
                                 + ", ".join(decrypting),
                      "hint": "Add these rules of the component claude-settings to permissions.deny."})
        lacking = [rule for rule in lacking if rule not in decrypting]
    if lacking:
        found.append({"level": "note", "where": ".claude/settings.json",
                      "message": "lacks these rules of the component claude-settings, which apply does not add to "
                                 "a settings file that exists: " + ", ".join(lacking),
                      "hint": "Add the rules to permissions.deny, keeping each exemption with ! after the rule "
                              "it exempts from."})
    return found


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv, ID, findings))
