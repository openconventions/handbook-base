#!/usr/bin/env python3
"""The check of the kit component renovate-pin (rule DEP-1): renovate.json extends the Renovate preset of
the vendored handbook release at exactly that release's version, so the rules of the update service
change together with the handbook. In a public repository renovate.json also says whether pull requests
carry release notes, because those of private repositories would become public there.

    python3 check.py <repository> [--options <JSON object>]

Prints one findings object to stdout and exits with 0 (no errors), 1 (errors) or 2 (could not run), as
spec/tooling.md of common says. Python standard library only; reads the repository, writes nothing.
"""

import json
import sys
import tomllib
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


ID = "renovate-pin"


def is_public(repo):
    try:
        return tomllib.loads((repo / "repository.toml").read_text(encoding="utf-8")).get("visibility") == "public"
    except (OSError, ValueError):
        return False


def findings(repo, options):
    """Warnings, as rule DEP-1 is a SHOULD rule."""
    handbook = repo / str(options.get("handbook_dir", "external/handbook/"))
    try:
        manifest = json.loads((handbook / "manifest.json").read_text(encoding="utf-8"))
        name, version = str(manifest["name"]), str(manifest["version"])
    except (OSError, ValueError, KeyError, TypeError):
        return [{"level": "warning", "where": str(options.get("handbook_dir", "external/handbook/")),
                 "message": "holds no handbook release with a manifest", "hint": "Vendor the handbook release."}]
    try:
        config = json.loads((repo / "renovate.json").read_text(encoding="utf-8"))
    except OSError:
        return [{"level": "warning", "where": "renovate.json", "message": "is missing",
                 "hint": "Run handbook.py apply, which copies renovate.json of the component renovate-config."}]
    except ValueError:
        return [{"level": "warning", "where": "renovate.json", "message": "is no valid JSON",
                 "hint": "Correct renovate.json; it extends the preset of the handbook release."}]
    extends = config.get("extends", []) if isinstance(config, dict) else []
    presets = [entry for entry in extends if isinstance(entry, str) and entry.partition(">")[2].startswith(f"{name}//")]
    expected = f"#v{version}"
    found = []
    # A warning, because the check cannot know whether a source is private; any explicit value is an answer.
    if is_public(repo) and isinstance(config, dict) and "fetchChangeLogs" not in config:
        found.append({"level": "warning", "where": "renovate.json", "message": "does not set fetchChangeLogs in a "
                      "public repository, so Renovate copies the release notes of private repositories, such as the "
                      "handbook's, into public pull requests", "hint": 'Add "fetchChangeLogs": "off"; where every '
                      'source is public, say so with "fetchChangeLogs": "pr".'})
    if not (handbook / "kit/renovate-preset/default.json").is_file():
        found.append({"level": "warning", "where": str(options.get("handbook_dir", "external/handbook/")),
                      "message": "ships no Renovate preset (kit/renovate-preset/default.json), so renovate.json "
                                 "extends nothing", "hint": "Keep the component renovate-preset in the handbook, "
                                 "or deselect renovate-config and renovate-pin with it."})
    if not presets:
        return found + [{"level": "warning", "where": "renovate.json",
                         "message": f"does not extend the Renovate preset of the handbook release {name}",
                         "hint": f"Add github>{name}//dist/kit/renovate-preset/default{expected} to extends."}]
    return found + [{"level": "warning", "where": "renovate.json",
                     "message": f"extends {entry}, but the vendored handbook release is {version}",
                     "hint": f"Raise the tag to {expected} together with the vendored handbook, in one change."}
                    for entry in presets if not entry.endswith(expected)]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv, ID, findings))
