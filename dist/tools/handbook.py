#!/usr/bin/env python3
"""Checks, builds, audits and applies an organisation's handbook (spec/profiles.md, spec/kit.md).

    handbook.py init <dir> --name <organisation> --licence <SPDX> --copyright <line> [options]
    handbook.py init-repository <repo-dir> --kind <kinds> --visibility private|public [options]
    handbook.py check <profile-dir> [--since <previous dist or a file of old IDs>]
    handbook.py build <profile-dir> [--out <dist>] [--check] [--since <previous dist or a file of old IDs>]
    handbook.py audit <profile-dir or release-dir> [<repo-dir> ...] [--report <file.json>]
                      [--markdown <file.md>] [--today YYYY-MM-DD] [--no-checks] [--network] [--strict] [--all]
    handbook.py apply <repo-dir> [--check]

Every command takes --json: it then prints one findings object (findings.schema.json of common)
to stdout instead of its text output. Exit codes: 0 no errors, 1 errors found, 2 usage error or the
tool could not run (spec/tooling.md of common).

The profile directory holds handbook.toml and VERSION, optionally exceptions.toml, own rules under
rules/, own labels under locales/, translations under translations/ and own kit components under
kit/. The catalogue comes from [standard].source, relative to the profile directory: a vendored
release of handbook-base, or the root of handbook-base itself; both hold catalog/, locales/, kit/,
schemas/ and LICENSES/. apply needs no profile: it reads repository.toml of the repository and the
handbook release vendored there. audit also takes a built handbook release instead of the profile,
so that a repository can audit itself with the tool its vendored handbook release ships; it runs the
checks of the release vendored in each repository (kit components of kind check).

Python 3.11 or later with jsonschema 4.18 or later. Ships next to oc_release.py of common in every
release of handbook-base and in every handbook release built from it; in the repository of
handbook-base it imports oc_release from the vendored release of common in external/common/. Text files are written with \n line
endings and output is UTF-8 on every system.
"""

import argparse
import calendar
import datetime
import fnmatch
import io
import json
import os
import re
import posixpath
import shutil
import signal
import string
import subprocess
import sys
import tempfile
import textwrap
import threading
import tomllib
import traceback
from collections import namedtuple
from pathlib import Path

sys.dont_write_bytecode = True  # running from a vendored release must not add __pycache__ to it
TOOL = "handbook.py"
TOOL_ROOT = Path(__file__).resolve().parent.parent  # holds schemas/ and VERSION next to tools/
COMMON = "external/common"  # the vendored release of common in the repository of handbook-base


def common_part(root, kind):
    """Where a part of common is below root: kind "tools" (oc_release.py) or "schemas" (the
    manifest and findings schemas). A release ships them in tools/ and schemas/common/v1/; the
    repository of handbook-base has them in its vendored external/common/."""
    root = Path(root)
    if kind == "tools":
        shipped, vendored = root / "tools", root / COMMON / "tools"
        return shipped if (shipped / "oc_release.py").is_file() else vendored
    shipped, vendored = root / "schemas" / "common" / "v1", root / COMMON / "schemas" / "v1"
    return shipped if shipped.is_dir() else vendored


sys.path[:0] = [str(Path(__file__).resolve().parent), str(common_part(TOOL_ROOT, "tools"))]


def base_version():
    """The version of the handbook-base release this tool belongs to.

    In a release of handbook-base it is VERSION; in a handbook release built from it, the version of
    the base that its manifest names.
    """
    try:
        return (TOOL_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        pass
    try:
        manifest = json.loads((TOOL_ROOT / "manifest.json").read_text(encoding="utf-8"))
        return str(manifest["standard"]["version"])
    except (OSError, ValueError, KeyError, TypeError):
        return "0.0.0-unknown"


try:
    import oc_release  # noqa: E402
    from jsonschema import Draft202012Validator, FormatChecker  # noqa: E402
    from referencing import Registry, Resource  # noqa: E402
except ImportError as missing:  # the tool cannot run: exit code 2, as tooling.md of common says
    message = f"cannot run: {missing}"
    hint = "Run the tool with Python 3.11 or later and jsonschema 4.18 or later, as the dev shell provides."
    if "--json" in sys.argv:
        print(json.dumps({"tool": TOOL, "version": base_version(), "command": "", "target": "", "ok": False,
                          "findings": [{"level": "error", "where": TOOL, "message": message, "hint": hint}]}))
    print(f"error: {TOOL}: {message}\n  hint: {hint}", file=sys.stderr)
    sys.exit(2)

STANDARD = "openconventions/handbook-base"
STANDARD_URL = "https://github.com/openconventions/handbook-base"
CANONICAL = "en"
APPLIES = ("active", "deprecated")  # statuses whose rules are part of a handbook
SECTIONS = ("Rule", "Why", "Example")
REQUIRED_SECTIONS = ("Rule", "Why")
TRANSLATION_KEYS = {"id", "revision", "title", "short"}
RESERVED_AREAS = {"handbook", "deviations"}  # agents/handbook.md and docs/deviations.md
REPOSITORY_FILE = "repository.toml"
DEFAULT_HANDBOOK_DIR = "external/handbook/"  # the default of the parameter handbook_dir (AGT-3)
KIT_FILE = "kit.json"
CATALOGUE_LICENCE = "CC-BY-4.0"
TOOLS_LICENCE = "Apache-2.0"  # the tools and schemas that a handbook release ships

RULE_ID = re.compile(r"^(?P<own>X-)?(?P<family>[A-Z]{2,6})-(?P<n>[1-9][0-9]*)$")
RULE_FILE = re.compile(r"^(?P<id>[^.]+)\.(?P<lang>[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)\.md$")
BUILTIN_PARAMS = ("release_version", "release_name")  # filled in by the build; nothing declares them
PARAM = re.compile(r"(?<!\$)\{\{\s*([a-z_][a-z0-9_]*)\s*\}\}")  # other {{…}} and ${{…}} stay text
VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?$")  # SemVer
LANG = re.compile(r"^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")

# label: (key, values) of a finding whose message and hint are labels audit_<key> and audit_<key>_hint,
# so that the conformance report shows them in the handbook's language.
Finding = namedtuple("Finding", "level where message hint code label", defaults=(None, None, None))
PLACEHOLDER = "PLACEHOLDER written by handbook.py init"  # first line of a licence text to replace
CATALOGUE_HINT = ("The catalogue release in standard.source is broken: vendor an unchanged release of "
                  "handbook-base again (vendir sync).")
VENDOR_HINT = "Vendor the release into {folder} again unchanged (vendir sync); never edit vendored files."
SENTENCE_HINT = ("Write the {field} in {file} as at least one full sentence: two words, twelve characters "
                 "and a full stop, question mark or exclamation mark at the end.")


COMMON_DOCS = {"releases.md", "tooling.md", "extension-model.md", "glossary.md"}


def spec_doc(document, section=None):
    """Where a document of the specification is: in the release of handbook-base this tool belongs to,
    relative to the current folder, so that hints point into the vendored release. A document of
    common is in spec/common/ of the release, or in external/common/spec/ of the repository of
    handbook-base."""
    if document in COMMON_DOCS:
        shipped, vendored = TOOL_ROOT / "spec" / "common" / document, TOOL_ROOT / COMMON / "spec" / document
        path = shipped if shipped.is_file() else vendored
        origin = "common"
    else:
        path, origin = TOOL_ROOT / "spec" / document, "handbook-base"
    if path.is_file():
        try:
            where = Path(os.path.relpath(path)).as_posix()
        except ValueError:  # another drive on Windows
            where = path.as_posix()
    else:
        where = f"spec/{document} of {origin}"
    return f"{where} ({section})" if section else where


AMENDMENT_HINT = ("Write {where} as amend/<ID>.<lang>.md: a +++ front matter block with rule = \"<ID>\" "
                  "(and optionally applies_to and widen), then the text in Markdown without first- or "
                  "second-level headings ({spec}).")
RULE_FORMAT_HINT = ("Write the file in the rule format: a +++ front matter block, then the sections "
                    "## Rule, ## Why and optionally ## Example ({spec}).")


# Helpers


class Findings:
    """Errors, warnings and notes, in the order they were found; each may carry a hint how to fix it."""

    def __init__(self):
        self.items = []

    def add(self, level, where, message, hint=None, code=None, label=None):
        self.items.append(Finding(level, str(where), message, hint, code, label))

    def error(self, where, message, hint=None, code=None):
        self.add("error", where, message, hint, code)

    def warning(self, where, message, hint=None, code=None):
        self.add("warning", where, message, hint, code)

    def note(self, where, message, hint=None):
        self.add("note", where, message, hint)

    def count(self, level):
        return sum(1 for item in self.items if item.level == level)

    def print(self, stream):
        for item in self.items:
            print(f"{item.level}: {item.where}: {item.message}", file=stream)
            if item.hint:
                print(f"  hint: {item.hint}", file=stream)

    def as_json(self, levels=("error", "warning", "note")):
        """The findings in the shared format of findings.schema.json."""
        return [
            {"level": item.level, "where": item.where, "message": item.message,
             **({"hint": item.hint} if item.hint else {})}
            for item in self.items if item.level in levels
        ]


def plain(value):
    """TOML dates become ISO strings, as in JSON."""
    if isinstance(value, (datetime.date, datetime.datetime, datetime.time)):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    return value


def as_date(value):
    return datetime.date.fromisoformat(str(value)[:10])


def is_sentence(text):
    """At least one full sentence: two words, twelve characters and a closing punctuation mark."""
    text = text.strip().rstrip(")\"'»«”“’‘")
    return len(text) >= 12 and len(text.split()) >= 2 and text[-1:] in (".", "!", "?")


def candidates(lang):
    """Languages to try in order: the tag, its primary subtag, then the canonical language."""
    return list(dict.fromkeys([lang, lang.split("-")[0], CANONICAL]))


def fenced(lines):
    """Yields (line, inside_code_fence) so that headings in code blocks are left alone."""
    fence = ""
    for line in lines:
        stripped = line.lstrip()
        if not fence and stripped[:3] in ("```", "~~~"):
            fence = stripped[:3]
            yield line, True
        elif fence and stripped.startswith(fence):
            fence = ""
            yield line, True
        else:
            yield line, bool(fence)


# Emojis as decision 0020 of the project means them: pictographs, dingbats and their variation selector.
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")
LEGEND_PLACES = ("deviations", "exceptions", "explanations")  # legend keys besides areas, levels and rules
# One emoji as a person sees it: a keycap, a flag of two regional indicators, or a pictograph with an
# optional variation selector or skin tone, joined to more of them by zero-width joiners, with an
# optional tag sequence (subdivision flags).
_PICTOGRAPH = ("[\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\u00A9\u00AE\u203C\u2049"
               "\u2122\u2139\u2194-\u2199\u21A9\u21AA\u3030\u303D\u3297\u3299](?:\uFE0F|[\U0001F3FB-\U0001F3FF])?")
ONE_EMOJI = re.compile(f"^(?:[0-9#*]\uFE0F?\u20E3|[\U0001F1E6-\U0001F1FF]{{2}}|{_PICTOGRAPH}(?:\u200D{_PICTOGRAPH})*"
                       "(?:[\U000E0020-\U000E007E]+\U000E007F)?)$")


# One emoji as decoration may be: a keycap, a flag, or a character that EMOJI matches or that a variation
# selector shows as an emoji (©️, ↔️, Ⓜ️), with a skin tone, joined parts and a tag sequence.
_UNIT = ("(?:[\U0001F000-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF](?:\uFE0F|[\U0001F3FB-\U0001F3FF])?"
         "|[^\\s\uFE0F]\uFE0F|\uFE0F)")
EMOJI_GRAPHEME = (f"(?:[0-9#*]\uFE0F?\u20E3|[\U0001F1E6-\U0001F1FF]{{2}}|{_UNIT}(?:\u200D{_UNIT})*"
                  "(?:[\U000E0020-\U000E007E]+\U000E007F)?)")
LEADING_EMOJI = re.compile(rf"^(\s*(?:[-*+]|[0-9]+[.)])\s+){EMOJI_GRAPHEME}\s*")  # of a list item
CELL_EMOJI = re.compile(rf"^\s*{EMOJI_GRAPHEME}\s*$")  # a table cell that is one emoji
TABLE_ROW = re.compile(r"^\s*\|")


def outside_code(line):
    """The parts of a line outside its code spans, whose text is content (an emoji in `…` stays)."""
    spans, parts, start = code_spans(line), [], 0
    for begin, end in spans:
        parts.append(line[start:begin])
        start = end
    return parts + [line[start:]]


def undecorated(line):
    """A line without the decoration that decision 0020 allows under guided: the emoji that leads a list
    item and a table cell that is one emoji. Every other emoji stays."""
    match = LEADING_EMOJI.match(line)
    if match:
        return match[1] + line[match.end():]
    if TABLE_ROW.match(line):
        return "|".join(" " if CELL_EMOJI.match(cell) else cell for cell in line.split("|"))
    return line


def emoji_lines(text, decorated=False):
    """The lines of a text with an emoji outside code blocks and code spans; with decorated, the
    decoration that undecorated() takes away does not count."""
    found = []
    for line, in_fence in fenced(text.split("\n")):
        rest = undecorated(line) if decorated else line
        if not in_fence and any(EMOJI.search(part) for part in outside_code(rest)):
            found.append(line)
    return found


def without_decoration(text):
    """Text without the decoration of list items and table cells, for the files for agents."""
    return "\n".join(line if in_fence else undecorated(line) for line, in_fence in fenced(text.split("\n")))


def code_spans(line):
    """[(start, end)] of the code spans of a line: a run of backticks up to the next run of the same
    length (CommonMark); a run without its partner is plain text."""
    runs, spans, k = [(m.start(), m.end()) for m in re.finditer(r"`+", line)], [], 0
    while k < len(runs):
        length = runs[k][1] - runs[k][0]
        close = next((j for j in range(k + 1, len(runs)) if runs[j][1] - runs[j][0] == length), None)
        if close is None:
            k += 1
            continue
        spans.append((runs[k][0], runs[close][1]))
        k = close + 1
    return spans


def shift_headings(text, levels):
    lines = []
    for line, in_fence in fenced(text.split("\n")):
        if not in_fence and HEADING.match(line):
            line = "#" * levels + line
        lines.append(line)
    return "\n".join(lines)


def read_toml(path, findings, where):
    try:
        return plain(tomllib.loads(Path(path).read_text(encoding="utf-8")))
    except OSError as error:
        hint = (f"Create {where}; for a new handbook, handbook.py init writes a skeleton."
                if where == "handbook.toml" else f"Make {where} a readable file.")
        findings.error(where, f"cannot be read: {error.strerror}", hint)
    except tomllib.TOMLDecodeError as error:
        findings.error(where, f"does not parse: {error}", f"Fix the TOML syntax of {where} where the "
                       "message points.")
    return None


def front_matter(path):
    """(front matter, the lines after it) of a file that starts with a +++ block; raises ValueError."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[0].rstrip() != "+++":
        raise ValueError("does not start with a +++ front matter block")
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "+++"), None)
    if end is None:
        raise ValueError("the front matter block is not closed with +++")
    try:
        return plain(tomllib.loads("\n".join(lines[1:end]))), lines[end + 1:]
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"the front matter does not parse: {error}") from None


def parse_amendment_file(path):
    """(front matter, Markdown body) of amend/<ID>.<lang>.md; raises ValueError with the reason. The body
    has no first- or second-level headings, because the build puts it below the rule's Rule section."""
    meta, lines = front_matter(path)
    for line, in_fence in fenced(lines):
        heading = HEADING.match(line) if not in_fence else None
        if heading and len(heading[1]) <= 2:
            raise ValueError(f"has the heading '{line.strip()}'; an amendment's text uses headings of level "
                             "three or lower")
    return meta, "\n".join(lines).strip("\n")


def parse_rule_file(path):
    """Returns (front matter, {section: text}); raises ValueError with the reason."""
    meta, lines = front_matter(path)
    sections, current = {}, None
    for line, in_fence in fenced(lines):
        if not in_fence and line.startswith("## "):
            current = line[3:].strip()
            if current not in SECTIONS:
                raise ValueError(f"unknown section '## {current}'; sections are {', '.join(SECTIONS)}")
            if current in sections:
                raise ValueError(f"section '## {current}' appears twice")
            sections[current] = []
        elif current is None:
            if line.strip():
                raise ValueError("text before the first section")
        else:
            sections[current].append(line)
    return meta, {name: "\n".join(body).strip("\n") for name, body in sections.items()}


def load_schemas(root):
    """Schemas of the source and the schemas of common by file name, resolved by their $id without
    network access."""
    schemas, resources = {}, []
    common = common_part(root, "schemas")
    paths = sorted((root / "schemas").rglob("*.schema.json"))
    paths += [] if common.is_relative_to(root / "schemas") else sorted(common.glob("*.schema.json"))
    for path in paths:
        schema = json.loads(path.read_text(encoding="utf-8"))
        resources.append((schema["$id"], Resource.from_contents(schema)))
        if path.parent.name == "v1":
            schemas[path.name] = schema
    return schemas, Registry().with_resources(resources)


# Where each schema is explained, for the hints of validation errors.
SCHEMA_DOCS = {
    "handbook.schema.json": ("profiles.md", "profile file"),
    "exceptions.schema.json": ("deviations.md", None),
    "rule.schema.json": ("rules.md", None),
    "amendment.schema.json": ("profiles.md", "amendments"),
    "component.schema.json": ("kit.md", None),
    "repository.schema.json": ("profiles.md", "repository declaration"),
}


def schema_hint(name, error, where):
    """How to fix one validation error, naming the file and the field."""
    if name not in SCHEMA_DOCS:  # a file the build writes, such as manifest.json or kit.json
        return ("Build the release again with handbook.py build and vendor it unchanged; never edit "
                "the files of a release.")
    field = ".".join(map(str, error.absolute_path))
    doc = spec_doc(*SCHEMA_DOCS[name])
    if error.validator == "required":
        missing = re.match(r"'([^']+)'", error.message)
        key = missing[1] if missing else "the missing field"
        return f"Add {field + '.' if field else ''}{key} to {where}, as {doc} describes."
    if error.validator == "additionalProperties":
        return (f"Remove the unknown field{' of ' + field if field else ''} from {where}, or correct its "
                f"spelling ({doc}).")
    return f"Correct {field or 'the content'} in {where} so that it matches {doc}."


def validate(schemas, registry, name, data, where, findings):
    """Validates data against a schema by file name; reports every error. True if valid."""
    validator = Draft202012Validator(schemas[name], registry=registry, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: [str(p) for p in e.absolute_path])
    for error in errors:
        path = "/".join(map(str, error.absolute_path)) or "(root)"
        findings.error(where, f"{path}: {error.message}", schema_hint(name, error, where))
    return not errors


def placeholders(text):
    """The names of the {placeholders} of a label."""
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def safe_path(path):
    """A normalised relative POSIX path inside the repository, or None if it would leave it."""
    normal = posixpath.normpath(path)
    if posixpath.isabs(normal) or normal == ".." or normal.startswith("../") or "\\" in normal:
        return None
    return normal


def inside(path, folder):
    """Whether path is folder or lies in it, ignoring case (file systems may ignore it too)."""
    path, folder = str(path).casefold(), str(folder).casefold().rstrip("/" + os.sep)
    return path == folder or path.startswith(folder + "/") or path.startswith(folder + os.sep)


def reserved_target(path, base):
    """Whether a target path lies in .git/ or in the handbook folder base, where no kit file goes."""
    return any(inside(path, posixpath.normpath(folder)) for folder in (".git", base))


def create_file(dest, data):
    """Writes a new file; fails if anything, also a link, is already there (O_EXCL)."""
    with open(dest, "xb") as handle:
        handle.write(data)


def applies(applies_to, declaration):
    """Whether applies_to of a rule or component covers a repository; without a declaration, yes."""
    if declaration is None:
        return True
    kinds, visibility = applies_to["kind"], applies_to["visibility"]
    return ("all" in kinds or bool(set(kinds) & set(declaration["kind"]))) and (
        "all" in visibility or declaration["visibility"] in visibility
    )


class Locale:
    """Labels of the built handbook from locales/<lang>.toml, falling back to English.

    folders are tried in order for each language: the organisation's locales/ first, then the
    catalogue's, so an organisation can override labels or add a language.
    """

    def __init__(self, folders, lang, findings):
        folders = [folder for folder in folders if folder is not None]
        self.base = tomllib.loads((folders[-1] / f"{CANONICAL}.toml").read_text(encoding="utf-8"))
        self.chain, self.lang = [], CANONICAL
        for candidate in candidates(lang):
            found = [
                tomllib.loads(path.read_text(encoding="utf-8"))
                for path in (folder / f"{candidate}.toml" for folder in folders)
                if path.is_file()
            ]
            if found and not self.chain and candidate != CANONICAL:
                self.lang = candidate
                missing = sorted(set(self.base) - {key for labels in found for key in labels})
                if missing:
                    findings.note("locales", f"labels missing in '{candidate}', using a fallback for: "
                                  + ", ".join(missing))
            self.chain += found
        if self.lang != lang:
            findings.note("locales", f"no labels for '{lang}', using '{self.lang}'")

    def __call__(self, key, /, **values):
        label = next((labels[key] for labels in self.chain if key in labels), self.base[key])
        return label.format(**values)

    def resolved(self):
        """Every label with its value in this language, falling back like __call__."""
        return {key: next((labels[key] for labels in self.chain if key in labels), self.base[key])
                for key in self.base}

    def has(self, key):
        return key in self.base


_ENGLISH = []


def english():
    """The English labels of the release this tool belongs to, which hold the findings of the audit."""
    if not _ENGLISH:
        _ENGLISH.append(Locale([TOOL_ROOT / "locales"], CANONICAL, Findings()))
    return _ENGLISH[0]


def say(f, level, where, key, /, **values):
    """A finding of the audit whose message is the label audit_<key> and whose hint is audit_<key>_hint, if
    there is one: in English in the findings, in the handbook's language in the conformance report."""
    en = english()
    hint = en(f"audit_{key}_hint", **values) if en.has(f"audit_{key}_hint") else None
    f.add(level, where, en(f"audit_{key}", **values), hint, label=(key, values))


def localised_finding(item, t):
    """(message, hint) of a finding in the language of the labels t."""
    if item.label is None:
        return item.message, item.hint
    key, values = item.label
    hint, en = item.hint, english()
    if hint and en.has(f"audit_{key}_hint") and hint == en(f"audit_{key}_hint", **values):
        hint = t(f"audit_{key}_hint", **values)  # not a hint of the check's own
    return t(f"audit_{key}", **values), hint


class Rule:
    def __init__(self, rule_id, origin, path, meta, sections, family):
        self.id, self.origin, self.path = rule_id, origin, path
        self.meta, self.sections, self.family = meta, sections, family
        self.lang = CANONICAL  # the language of the canonical file
        self.translations = {}  # lang -> (front matter, sections)
        self.own_translations = {}  # the organisation's translations of a catalogue rule
        self.area = None
        self.number = int(RULE_ID.match(rule_id)["n"])

    @property
    def level(self):
        return self.meta["level"]

    @property
    def revision(self):
        return self.meta["revision"]


class Component:
    """A kit component: kit/<id>/component.toml and its files."""

    def __init__(self, origin, folder, meta):
        self.id, self.origin, self.folder, self.meta = meta["id"], origin, folder, meta

    @property
    def delivery(self):
        return self.meta.get("delivery", "reference")  # a check stays in the release

    def sources(self):
        """The component's own files: those that targets deliver (targets with release name release
        files) and the file a check runs."""
        found = [target["source"] for target in self.meta.get("targets", []) if "source" in target]
        return list(dict.fromkeys(found + ([self.meta["run"]] if "run" in self.meta else [])))

    def variants(self, source):
        """{language: path} of the translated variants of a source: template.de.md next to template.md."""
        path = Path(source)
        if not path.suffix:
            return {}
        found = {}
        for candidate in sorted((self.folder / path.parent).glob(f"{path.stem}.*{path.suffix}")):
            lang = candidate.name[len(path.stem) + 1 : -len(path.suffix)]
            if LANG.match(lang) and lang != CANONICAL:
                found[lang] = candidate
        return found

    def variant(self, source, lang):
        """(language, path) of the file to ship for a source in the handbook's language."""
        variants = self.variants(source)
        for candidate in candidates(lang):
            if candidate in variants:
                return candidate, variants[candidate]
        return CANONICAL, self.folder / source


# Loading and checking


class Handbook:
    """A profile with its catalogue, loaded and checked against the schemas and the spec."""

    def __init__(self, profile_dir):
        self.dir = Path(profile_dir).resolve()
        self.source = None
        self.findings = Findings()
        self.profile, self.deviations, self.catalog = {}, {}, {}
        self.rules, self.components = {}, {}
        self.version = self.catalogue_version = None
        self.declared = {}  # parameter name -> declaration, from rules and kit components
        self.rule_params = set()  # names declared by rules
        self.own_area_titles = {}
        self.pages = {}  # key -> (title, text) of pages/<key>.md
        self.amendments = {}  # rule ID -> the amendment of amend/<ID>.<lang>.md in the handbook's language
        self.amendment_texts = []  # (file, text) of every file in amend/, for the check of emojis
        self.retitled = []  # catalogue areas with a title of the organisation
        self.executable = set()
        self._localised = {}
        self.loaded = self._load()

    # Paths and lookups

    def rel(self, path):
        """A path as findings show it: relative to the profile folder, also for the catalogue."""
        try:
            return Path(os.path.relpath(path, self.dir)).as_posix()
        except ValueError:  # another drive on Windows
            return Path(path).as_posix()

    @property
    def packs(self):
        return self.profile.get("packs", [])

    @property
    def organisation(self):
        return self.profile["organisation"]["name"]

    @property
    def copyright(self):
        """The organisation's copyright lines, for its part of the release."""
        lines = self.profile["organisation"]["copyright"]
        return [lines] if isinstance(lines, str) else list(lines)

    @property
    def release(self):
        return {"name": self.profile["release"]["name"], "version": self.version}

    def in_handbook(self, rule):
        return rule.meta["pack"] in self.packs and rule.meta["status"] in APPLIES

    def handbook_rule(self, rule_id, where, entry="the entry"):
        """The rule if it is part of this handbook; reports an error otherwise."""
        rule = self.rules.get(rule_id)
        file = where.split(":")[0]
        if rule is None:
            self.findings.error(where, f"{rule_id} is not a rule of the catalogue or of the profile",
                                f"Correct the rule ID {rule_id} in {file}, or remove {entry}.")
        elif not self.in_handbook(rule):
            adopted = rule.meta["pack"] in self.packs
            reason = (
                f"its pack '{rule.meta['pack']}' is not adopted"
                if not adopted
                else f"its status is '{rule.meta['status']}'"
            )
            hint = (f"Add '{rule.meta['pack']}' to packs in handbook.toml, or remove {entry} from {file}."
                    if not adopted else f"Remove {entry} from {file}; the rule is no longer part of a handbook.")
            self.findings.error(where, f"{rule_id} is not part of this handbook: {reason}", hint)
            rule = None
        return rule

    def param(self, name, default):
        return self.profile.get("params", {}).get(name, default)

    def param_values(self, rule):
        return {
            name: self.param(name, spec["default"]) for name, spec in rule.meta.get("params", {}).items()
        }

    def fill(self, text):
        """Fills in {{parameters}} of rules and kit components with the profile's values."""
        def value(match):
            name = match[1].strip()
            if name in BUILTIN_PARAMS:
                return self.builtin(name)
            return str(self.param(name, self.declared[name]["default"])) if name in self.declared else match[0]

        return PARAM.sub(value, text)

    def builtin(self, name):
        """The value of a built-in parameter: release_version from VERSION, release_name from [release]."""
        return {"release_version": self.version,
                "release_name": self.profile.get("release", {}).get("name", "")}[name]

    def handbook_dir(self):
        value = str(self.param("handbook_dir", DEFAULT_HANDBOOK_DIR))
        return value if value.endswith("/") else value + "/"

    def parameter_table(self):
        """{name: {value, enum, order, rules}} of the parameters that the rules of the handbook declare,
        with the handbook's value; enum and order only where declared."""
        table = {}
        for rule in self.handbook_rules():
            for name, spec in rule.meta.get("params", {}).items():
                entry = table.setdefault(name, {"value": self.param(name, spec["default"]),
                                                **{key: spec[key] for key in ("enum", "order") if key in spec},
                                                "rules": []})
                entry["rules"].append(rule.id)
        return table

    def validate(self, name, data, where):
        return validate(self.schemas, self.registry, name, data, where, self.findings)

    def locale(self, findings, lang=None):
        own = self.dir / "locales"
        return Locale([own if own.is_dir() else None, self.source / "locales"],
                      lang or self.profile["standard"]["language"], findings)

    def kit_components(self):
        """The components of this handbook: those of the adopted packs, catalogue first, without
        the catalogue components that an own component replaces."""
        chosen = [c for c in self.components.values() if c.meta["pack"] in self.packs]
        left_out = {c.meta["replaces"] for c in chosen if "replaces" in c.meta} | self.kit_deselected()
        chosen = [c for c in chosen if c.id not in left_out]
        return sorted(chosen, key=lambda c: (c.origin != "catalogue", c.id))

    def kit_deselected(self):
        """Catalogue components that the organisation leaves out of its handbook (kit.deselect)."""
        return set(self.profile.get("kit", {}).get("deselect", []))

    def kit_strict(self):
        """Catalogue checks whose errors count like level = "error" (kit.strict)."""
        return list(self.profile.get("kit", {}).get("strict", []))

    def targets(self, component):
        """[(file in the release, path in the repository)] with parameters filled in."""
        return [
            (f"kit/{component.id}/{target['source']}" if "source" in target else target["release"],
             safe_path(self.fill(target["path"])))
            for target in component.meta.get("targets", []) if "path" in target  # fetched: no path
        ]

    def generated_paths(self):
        """The files of the release that the build writes for rules, which targets may link to."""
        areas = [*self.area_keys(self.handbook_rules()), *getattr(self, "pages", {})]
        return {"agents/handbook.md", "docs/handbook.md", "docs/deviations.md", "rules.json",
                *(f"{folder}/{area}.md" for folder in ("agents", "docs") for area in areas)}

    # The steps of loading

    def _load(self):
        f = self.findings
        self.profile = read_toml(self.dir / "handbook.toml", f, "handbook.toml")
        if self.profile is None:
            return False
        source = self.profile.get("standard", {}).get("source")
        if not isinstance(source, str):
            f.error("handbook.toml", "standard.source is missing",
                    'Add source = "external/handbook-base" under [standard] in handbook.toml.')
            return False
        self.source = (self.dir / source).resolve()
        if not (self.source / "catalog" / "catalog.toml").is_file():
            f.error("handbook.toml", f"standard.source: no catalog/catalog.toml in {self.rel(self.source)}",
                    f"Vendor handbook-base into {source} (vendir sync with vendir.yml, or a copy of the "
                    "dist/ folder of a release), or correct standard.source in handbook.toml.")
            return False
        self.schemas, self.registry = load_schemas(self.source)
        if not self.validate("handbook.schema.json", self.profile, "handbook.toml"):
            return False
        version = self.dir / "VERSION"
        if not version.is_file():
            f.error("VERSION", "is missing; it holds the version of the handbook release",
                    "Create VERSION next to handbook.toml with the version of the next release, such as 0.1.0.")
            return False
        self.version = version.read_text(encoding="utf-8").strip()
        if not VERSION.match(self.version):
            f.error("VERSION", f"'{self.version}' is not a version X.Y.Z without leading zeros",
                    "Write the version of the next release, such as 1.0.0, as the only line of VERSION.")
            return False
        self._check_changelog()
        if (self.dir / "exceptions.toml").exists():
            self.deviations = read_toml(self.dir / "exceptions.toml", f, "exceptions.toml")
            if self.deviations is None or not self.validate(
                "exceptions.schema.json", self.deviations, "exceptions.toml"
            ):
                return False
        self.catalog = read_toml(self.source / "catalog" / "catalog.toml", f, "catalog/catalog.toml")
        if self.catalog is None:
            return False
        catalogue_version = self.source / "VERSION"
        if not catalogue_version.is_file():
            f.error("handbook.toml", f"standard.source: no VERSION in {self.rel(self.source)}, the catalogue's "
                    "version",
                    CATALOGUE_HINT)
            return False
        self.catalogue_version = catalogue_version.read_text(encoding="utf-8").strip()
        self._check_source()
        self._load_structure()
        self._load_rules(self.source / "catalog" / "rules", "catalogue")
        self._load_rules(self.dir / "rules", "own")
        self._load_own_translations()
        self._load_components(self.source / "kit", "catalogue")
        self._load_components(self.dir / "kit", "own")
        self._assign_areas()
        self._load_pages()
        self._check_profile()
        self._load_amendments()
        self._check_kit()
        self._check_locales()
        self._check_licences()
        self._check_deviations()
        self._check_audiences()
        self._check_core_size()
        return True

    def _check_source(self):
        """The catalogue release in standard.source; its VERSION is the catalogue's version, which the
        profile does not repeat."""
        where = self.rel(self.source)
        if (self.source / oc_release.MANIFEST).exists():
            for problem in oc_release.verify(self.source):
                self.findings.error(where, problem, VENDOR_HINT.format(folder=where))
        elif self.source.is_relative_to(self.dir):
            # A release vendored into the handbook repository always carries its manifest.
            self.findings.error(where, f"has no {oc_release.MANIFEST}, so the vendored catalogue cannot be "
                                "verified", VENDOR_HINT.format(folder=where))
        else:
            self.findings.note(where, f"has no {oc_release.MANIFEST}: a working copy of handbook-base outside "
                               "the handbook repository, used as it is")

    def _check_changelog(self):
        """CHANGELOG.md next to handbook.toml has a section for VERSION (releases.md of common)."""
        path, version = self.dir / "CHANGELOG.md", self.version
        hint = (f"Add a section '## [{version}]' with what changed (such as Added, Changed, Deprecated, Removed, "
                "Fixed, Security, or category names of your own) to CHANGELOG.md next to handbook.toml; a major "
                "version also needs a section '### Migration'.")
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            self.findings.error("CHANGELOG.md", "is missing; every release has its section in it", hint)
            return
        if changelog_section(text, version) is None:
            self.findings.error("CHANGELOG.md", f"has no section for version {version} of VERSION", hint)

    def _load_structure(self):
        """Packs, families and areas of catalog.toml."""
        f = self.findings
        self.family_pack, self.family_area = {}, {}
        for pack, info in self.catalog.get("packs", {}).items():
            for family in info.get("families", []):
                if family in self.family_pack:
                    f.error("catalog/catalog.toml", f"family {family} belongs to two packs", CATALOGUE_HINT)
                self.family_pack[family] = pack
        for area, info in self.catalog.get("areas", {}).items():
            for family in info.get("families", []):
                if family in self.family_area:
                    f.error("catalog/catalog.toml", f"family {family} belongs to two areas", CATALOGUE_HINT)
                self.family_area[family] = area
        for family in self.family_pack:
            if family not in self.family_area:
                f.error("catalog/catalog.toml", f"family {family} has no area", CATALOGUE_HINT)
        self.families = list(self.family_pack)
        self.retired = {}  # rule ID -> reason: IDs that are never assigned again
        retired = self.catalog.get("retired", [])
        for entry in retired if isinstance(retired, list) else [retired]:
            if not (isinstance(entry, dict) and isinstance(entry.get("id"), str) and RULE_ID.match(entry["id"])
                    and not entry["id"].startswith("X-") and isinstance(entry.get("reason"), str)
                    and is_sentence(entry["reason"])):
                f.error("catalog/catalog.toml", f"retired: {entry!r} is not {{ id = \"<ID>\", reason = \"…\" }} "
                        "with a reason of one full sentence", CATALOGUE_HINT)
                continue
            self.retired[entry["id"]] = entry["reason"]
        for entry in self.profile.get("retired", []):
            where = f"handbook.toml: retired {entry['id']}"
            if not is_sentence(entry["reason"]):
                f.error(where, "the reason must be at least one full sentence",
                        SENTENCE_HINT.format(file="handbook.toml", field=f"reason of the retired ID {entry['id']}"))
            if entry["id"] in self.retired:
                f.error(where, f"{entry['id']} is retired twice",
                        f"Keep one entry of {entry['id']} in retired of handbook.toml.")
            self.retired[entry["id"]] = entry["reason"]

    def _load_rules(self, root, origin):
        f = self.findings
        if not root.is_dir():
            return
        found = {}
        for path in sorted(root.rglob("*.md")):
            match = RULE_FILE.match(path.name)
            if not match or path.parent.parent != root:
                f.error(self.rel(path), "rule files are named <family>/<ID>.<lang>.md",
                        "Move the file to rules/<family>/<ID>.<lang>.md, for example rules/hw/X-HW-1.en.md.")
                continue
            try:
                meta, sections = parse_rule_file(path)
            except ValueError as error:
                f.error(self.rel(path), str(error), RULE_FORMAT_HINT.format(spec=spec_doc("rules.md")))
                continue
            found.setdefault(match["id"], {})[match["lang"]] = (path, meta, sections)
        language = self.profile["standard"]["language"]
        for rule_id, files in found.items():
            # The catalogue is canonical in English. An organisation writes its own rules in the
            # language of its handbook: the one file with the full front matter is the canonical one.
            if origin == "catalogue":
                lang = CANONICAL if CANONICAL in files else None
            else:
                full = sorted(lang for lang, (_, meta, _) in files.items() if set(meta) - TRANSLATION_KEYS)
                if len(full) > 1:
                    for lang in full:
                        f.error(self.rel(files[lang][0]), f"{rule_id} has a full front matter in "
                                f"{', '.join(full)}; only its canonical file has one",
                                f"Keep the full front matter in the file in the handbook's language "
                                f"({rule_id}.{language}.md) and only id, revision, title and short in the others.")
                    continue
                lang = full[0] if full else None
            if lang is None:
                for path, _, _ in files.values():
                    if origin == "catalogue":
                        f.error(self.rel(path), f"translation without a canonical {rule_id}.{CANONICAL}.md",
                                CATALOGUE_HINT)
                    else:
                        f.error(self.rel(path), f"translation without a canonical file of {rule_id}",
                                f"Write {rule_id} with its full front matter (pack, level, applies_to, revision, "
                                f"status, title, short) in the handbook's language, as {rule_id}.{language}.md "
                                f"({spec_doc('rules.md', 'own rules')}).")
                continue
            rule = self._check_canonical(rule_id, origin, *files.pop(lang))
            if rule is None:
                continue
            rule.lang = lang
            for lang, (path, meta, sections) in sorted(files.items()):
                if self._check_translation(rule, path, meta, sections):
                    rule.translations[lang] = (meta, sections)

    def _check_texts(self, where, meta, sections, declared):
        for name in REQUIRED_SECTIONS:
            if name not in sections:
                self.findings.error(where, f"section '## {name}' is missing", f"Add a section '## {name}' to {where}.")
        texts = [meta.get("title", ""), meta.get("short", ""), *sections.values()]
        for name in sorted({n.strip() for text in texts for n in PARAM.findall(text)}):
            if name not in declared and name not in BUILTIN_PARAMS:
                self.findings.error(where, f"unknown parameter {{{{{name}}}}}; declare it in [params]",
                                    f"Declare [params.{name}] with description and default in the front "
                                    f"matter of the canonical file, or remove {{{{{name}}}}} from {where}.")

    def _check_canonical(self, rule_id, origin, path, meta, sections):
        f, where = self.findings, self.rel(path)
        if not self.validate("rule.schema.json", meta, where):
            return None
        if meta["id"] != rule_id:
            f.error(where, f"id {meta['id']} does not match the file name",
                    f'Set id = "{rule_id}" in the front matter of {where}, or rename the file.')
            return None
        if rule_id in self.rules:
            f.error(where, f"{rule_id} is defined twice", "Give one of the two rules a new ID; IDs are never reused.")
            return None
        if rule_id in self.retired and meta["status"] != "retired":
            f.error(where, f"{rule_id} is retired ({self.retired[rule_id]}) and never assigned again",
                    CATALOGUE_HINT if origin == "catalogue" else
                    f"Give the rule in {where} a new ID; IDs in retired of handbook.toml are never assigned again.")
            return None
        match = RULE_ID.match(rule_id)
        family = match["family"]
        if path.parent.name != family.lower():
            f.error(where, f"belongs in the folder {family.lower()}/", f"Move {where} into the folder {family.lower()}/.")
        if origin == "catalogue":
            if match["own"]:
                f.error(where, "catalogue IDs never start with X-", CATALOGUE_HINT)
            elif family not in self.family_pack:
                f.error(where, f"family {family} is not listed in catalog/catalog.toml", CATALOGUE_HINT)
            elif meta["pack"] != self.family_pack[family]:
                f.error(where, f"pack is '{meta['pack']}', but family {family} belongs to pack "
                        f"'{self.family_pack[family]}'", CATALOGUE_HINT)
        else:
            if not match["own"]:
                f.error(where, "own rules start with X- (for example X-HW-1)",
                        f"Rename the rule and its file with the prefix X-, for example X-{rule_id}.")
            if meta["pack"] not in self.packs:
                f.error(where, f"pack '{meta['pack']}' is not one of the adopted packs",
                        f"Set pack in the front matter of {where} to one of {', '.join(self.packs)}, or add "
                        f"'{meta['pack']}' to packs in handbook.toml.")
            elif family in self.family_pack and meta["pack"] != self.family_pack[family]:
                f.error(where, f"pack is '{meta['pack']}', but family {family} belongs to pack "
                        f"'{self.family_pack[family]}'",
                        f"Set pack = \"{self.family_pack[family]}\" in the front matter of {where}, or use "
                        "an own family such as X-HW.")
        params = meta.get("params", {})
        self._check_texts(where, meta, sections, params)
        for name, spec in params.items():
            if "enum" in spec and spec["default"] not in spec["enum"]:
                f.error(where, f"default of parameter {name} is not one of its allowed values",
                        f"Set params.{name}.default in the front matter of {where} to one of its enum values.")
            if not order_matches(spec):
                f.error(where, f"order of parameter {name} does not list exactly its allowed values",
                        f"List every value of params.{name}.enum once in params.{name}.order in the front matter "
                        f"of {where}, from the loosest to the strictest.")
        if meta["status"] == "deprecated" and not meta.get("replaced_by"):
            f.error(where, "a deprecated rule names its successor in replaced_by",
                    f'Add replaced_by = ["<ID>"] to the front matter of {where}.')
        if "must_from" in meta and meta["level"] != "SHOULD":
            f.error(where, f"must_from announces a rise to MUST, but the rule is a {meta['level']} rule",
                    CATALOGUE_HINT if origin == "catalogue" else
                    f"Remove must_from from {where}, or set level = \"SHOULD\" until that version.")
        own_family = origin == "own" and family not in self.family_pack
        rule = Rule(rule_id, origin, path, meta, sections, f"X-{family}" if own_family else family)
        self.rules[rule_id] = rule
        return rule

    def _check_translation(self, rule, path, meta, sections):
        f, where = self.findings, self.rel(path)
        before = f.count("error")
        extra = sorted(set(meta) - TRANSLATION_KEYS)
        if extra:
            f.error(where, f"a translation carries only id, revision, title and short, not {', '.join(extra)}",
                    f"Remove {', '.join(extra)} from the front matter of {where}; they come from the canonical file.")
        if meta.get("id") != rule.id:
            f.error(where, f"id {meta.get('id')} does not match the file name",
                    f'Set id = "{rule.id}" in the front matter of {where}.')
        if meta.get("revision") != rule.revision:
            f.error(where, f"revision {meta.get('revision')} differs from revision {rule.revision} of "
                    "the canonical file; update the translation",
                    f"Translate the changes of {rule.id}.{rule.lang}.md into {where} and set revision = {rule.revision}.")
        for key, limit in (("title", 80), ("short", 120)):
            if key in meta and not (isinstance(meta[key], str) and 0 < len(meta[key]) <= limit):
                f.error(where, f"{key} must be a text of 1 to {limit} characters",
                        f"Write {key} in the front matter of {where} as a text of at most {limit} characters.")
        self._check_texts(where, meta, sections, rule.meta.get("params", {}))
        return f.count("error") == before

    def _load_own_translations(self):
        """translations/<lang>/<family>/<ID>.<lang>.md: the organisation's translations of catalogue rules."""
        f, root = self.findings, self.dir / "translations"
        if not root.is_dir():
            return
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            where, parts = self.rel(path), path.relative_to(root).parts
            match = RULE_FILE.match(path.name)
            if not match or len(parts) != 3 or parts[0] != match["lang"] or match["lang"] == CANONICAL:
                f.error(where, "translations are named translations/<lang>/<family>/<ID>.<lang>.md, "
                        f"in a language other than {CANONICAL}",
                        "Move the file to translations/<lang>/<family>/<ID>.<lang>.md, for example "
                        "translations/fr/doc/DOC-7.fr.md.")
                continue
            rule = self.rules.get(match["id"])
            if rule is None or rule.origin != "catalogue":
                f.error(where, f"{match['id']} is not a rule of the catalogue; translations of own rules "
                        "live next to them in rules/",
                        "Correct the rule ID in the file name, or move the translation of an own rule next "
                        "to it in rules/<family>/.")
                continue
            if parts[1] != rule.family.lower():
                f.error(where, f"belongs in the folder translations/{parts[0]}/{rule.family.lower()}/",
                        f"Move {where} into translations/{parts[0]}/{rule.family.lower()}/.")
                continue
            try:
                meta, sections = parse_rule_file(path)
            except ValueError as error:
                f.error(where, str(error), RULE_FORMAT_HINT.format(spec=spec_doc("rules.md")))
                continue
            revision = meta.get("revision")
            if isinstance(revision, int) and revision < rule.revision:
                f.warning(where, f"revision {revision} is older than revision {rule.revision} of the "
                          "catalogue rule; the build skips it and falls back, in the end to English",
                          f"Translate the changes of the catalogue rule into {where} and set "
                          f"revision = {rule.revision}.")
                continue
            if self._check_translation(rule, path, meta, sections):
                rule.own_translations[match["lang"]] = (meta, sections)

    def _load_components(self, root, origin):
        f = self.findings
        if not root.is_dir():
            return
        for folder in sorted(root.iterdir()):
            where = self.rel(folder / "component.toml")
            if not folder.is_dir() or not (folder / "component.toml").is_file():
                f.error(self.rel(folder), "the kit holds one folder per component with a component.toml",
                        f"Add a component.toml to {self.rel(folder)} ({spec_doc('kit.md')}), or move it out of kit/.")
                continue
            meta = read_toml(folder / "component.toml", f, where)
            if meta is None or not self.validate("component.schema.json", meta, where):
                continue
            cid, own = meta["id"], meta["id"].startswith("x-")
            if cid != folder.name:
                f.error(where, f"id {cid} does not match the folder name",
                        f'Set id = "{folder.name}" in {where}, or rename the folder.')
                continue
            if origin == "catalogue" and (own or meta["kind"].startswith("x-")):
                f.error(where, "catalogue components and their kinds never start with x-", CATALOGUE_HINT)
            if origin == "own":
                if not own:
                    f.error(where, "own components start with x- (for example x-device-register)",
                            f"Rename the folder and the id in {where} with the prefix x-, for example x-{cid}.")
                if meta["pack"] not in self.packs:
                    f.error(where, f"pack '{meta['pack']}' is not one of the adopted packs",
                            f"Set pack in {where} to one of {', '.join(self.packs)}, or add '{meta['pack']}' "
                            "to packs in handbook.toml.")
            elif meta["pack"] not in self.catalog.get("packs", {}):
                f.error(where, f"pack '{meta['pack']}' is not in the catalogue", CATALOGUE_HINT)
            sources = set(Component(origin, folder, meta).sources())
            run = meta.get("run")
            if run and not run.endswith(".py") and run not in meta.get("executable", []):
                f.error(where, f"run: {run} is neither a Python file nor listed in executable",
                        f'Add "{run}" to executable in {where}, or make the check a Python file (.py).')
            if origin == "catalogue" and "replaces" in meta:
                f.error(where, "only own components replace a catalogue component", CATALOGUE_HINT)
            for key in ("templated", "executable"):
                for source in meta.get(key, []):
                    if source not in sources:
                        f.error(where, f"{key}: {source} is not the source of a target",
                                f'Remove {source} from {key} in {where}, or add a target with source = "{source}".')
            for source in sorted(sources):
                path = folder / source
                if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()):
                    f.error(where, f"source {source} is not a file of the component",
                            f"Add the file {source} to {self.rel(folder)}/ (a link does not count), or correct "
                            f"source in {where}.")
            for name, spec in meta.get("options", {}).items():
                if "enum" in spec and spec["default"] not in spec["enum"]:
                    f.error(where, f"default of option {name} is not one of its allowed values",
                            f"Set options.{name}.default in {where} to one of its enum values.")
                if not order_matches(spec):
                    f.error(where, f"order of option {name} does not list exactly its allowed values",
                            f"List every value of options.{name}.enum once in options.{name}.order in {where}, "
                            "from the loosest to the strictest.")
            check_only = [key for key in ("requirements", "network", "level") if key in meta]
            if check_only and meta["kind"] != "check":
                f.error(where, f"{', '.join(check_only)}: only a component of kind check has them",
                        f"Remove {', '.join(check_only)} from {where}.")
            elif meta.get("requirements") and not (run or "").endswith(".py"):
                f.error(where, "requirements: only a Python check declares Python packages it needs",
                        f"Remove requirements from {where}, or make the check a Python file (.py).")
            self.components[cid] = Component(origin, folder, meta)

    def _assign_areas(self):
        """Own families to areas, and the organisation's titles of areas, which come before the
        catalogue's: areas.<X-FAMILY> = { key, title } or areas.<area key> = { title }."""
        own_areas, retitled = {}, []
        for family, value in self.profile.get("areas", {}).items():
            if not family.startswith("X-"):
                self.own_area_titles[family] = value["title"]
                retitled.append(family)
                continue
            key, titles = (value, {}) if isinstance(value, str) else (value["key"], value["title"])
            own_areas[family] = key
            if titles:
                self.own_area_titles.setdefault(key, titles)
        self.own_areas = own_areas
        self.retitled = retitled
        for rule in self.rules.values():
            if rule.family in self.family_area:
                rule.area = self.family_area[rule.family]
            else:
                rule.area = own_areas.get(rule.family, "own")

    def _load_pages(self):
        """pages/<key>.md: own text that is no rule, such as how a repository is created, in the handbook's
        language; the build writes it into agents/<key>.md and docs/<key>.md and lists it."""
        f, root, self.pages = self.findings, self.dir / "pages", {}
        if not root.is_dir():
            return
        areas = set(self.catalog.get("areas", {})) | set(self.own_areas.values()) | {"own"}
        for path in sorted(root.iterdir()):
            where, key = self.rel(path), path.stem
            if path.suffix != ".md" or not re.match(r"^[a-z][a-z0-9-]*$", key) or not path.is_file():
                f.error(where, "pages are Markdown files pages/<key>.md with a key of lower-case letters, digits "
                        "and hyphens", "Rename the file to pages/<key>.md, such as pages/new-repository.md, or "
                        "move it out of pages/.")
                continue
            if key in RESERVED_AREAS or key in areas or key in LEGEND_PLACES or key in ("MUST", "SHOULD", "MAY"):
                reserved = sorted({*RESERVED_AREAS, *LEGEND_PLACES})
                f.error(where, f"'{key}' is the key of an area, of a generated file or of a place of the legend",
                        f"Rename {where} to a key other than an area key and {', '.join(reserved)}.")
                continue
            try:
                text = path.read_text(encoding="utf-8").strip("\n")
            except (OSError, UnicodeDecodeError):
                f.error(where, "is not a readable UTF-8 text", f"Save {where} as UTF-8 text.")
                continue
            if not text.startswith("# "):
                f.error(where, "does not start with its title, a heading '# …'",
                        f"Start {where} with a line '# <title>'.")
                continue
            self.pages[key] = (text.split("\n", 1)[0][2:].strip(), text)

    def _check_profile(self):
        f = self.findings
        for pack in self.packs:
            if pack not in self.catalog.get("packs", {}):
                f.error("handbook.toml", f"pack '{pack}' is not in the catalogue",
                        f"Remove '{pack}' from packs in handbook.toml; the catalogue's packs are "
                        f"{', '.join(self.catalog.get('packs', {}))}.")
        declared, first = {}, {}
        self.rule_params = {name for rule in self.rules.values() for name in rule.meta.get("params", {})}
        for rule in self.rules.values():
            for name, spec in rule.meta.get("params", {}).items():
                if name not in declared:
                    declared[name], first[name] = spec, rule.id
                elif any(spec.get(key) != declared[name].get(key) for key in ("default", "enum", "order")):
                    f.error(self.rel(rule.path), f"parameter {name} is declared differently by "
                            f"{first[name]}; parameters share one namespace, so use another name",
                            f"Rename params.{name} in the front matter of {self.rel(rule.path)}, or declare it "
                            f"with the default, enum and order of {first[name]}.")
        for component in self.components.values():
            for name, spec in component.meta.get("options", {}).items():
                if name not in declared:
                    declared[name], first[name] = spec, component.id
                elif any(spec.get(key) != declared[name].get(key) for key in ("default", "enum", "order")):
                    where = self.rel(component.folder / "component.toml")
                    f.error(where, f"option {name} is declared "
                            f"differently by {first[name]}; options share one namespace with parameters, "
                            "so use another name",
                            f"Rename options.{name} in {where}, or declare it with the default, enum and order "
                            f"of {first[name]}.")
        for name in sorted(set(declared) & set(BUILTIN_PARAMS)):
            owner = self.rules.get(first[name]) or self.components.get(first[name])
            where = self.rel(owner.path if isinstance(owner, Rule) else owner.folder / "component.toml")
            f.error(where, f"{name} is a built-in parameter; the build fills it in, so nothing declares it",
                    f"Remove the declaration of {name} from {where} and use {{{{{name}}}}} as it is.")
            del declared[name]
        self.declared = declared
        for name, value in self.profile.get("params", {}).items():
            if name in BUILTIN_PARAMS:
                f.error("handbook.toml", f"params.{name}: a built-in parameter, which the build fills in",
                        f"Remove params.{name} from handbook.toml; {{{{{name}}}}} takes its value from "
                        + ("VERSION." if name == "release_version" else "[release] name."))
            elif name not in declared:
                f.error("handbook.toml", f"params.{name}: no rule or kit component declares this parameter",
                        f"Remove params.{name} from handbook.toml or correct its spelling; declared are "
                        f"{', '.join(sorted(declared)) or 'none'}.")
            elif "enum" in declared[name] and value not in declared[name]["enum"]:
                allowed = ", ".join(map(str, declared[name]["enum"]))
                f.error("handbook.toml", f"params.{name}: '{value}' is not one of {allowed}",
                        f"Set params.{name} in handbook.toml to one of {allowed}.")
        own_families = {rule.family for rule in self.rules.values() if rule.origin == "own"}
        used = {rule.area for rule in self.handbook_rules()}
        for area in self.retitled:
            if area not in used:
                f.error("handbook.toml", f"areas.{area}: not an area with rules of this handbook",
                        f"Correct areas.{area} in handbook.toml to the key of an area with rules, such as "
                        f"{', '.join(sorted(used))}, or remove it.")
        for family, area in self.own_areas.items():
            if area in RESERVED_AREAS:
                f.error("handbook.toml", f"areas.{family}: '{area}' is reserved for a generated file",
                        f"Choose another key than {', '.join(sorted(RESERVED_AREAS))} for areas.{family} "
                        "in handbook.toml.")
            if family not in own_families:
                f.warning("handbook.toml", f"areas.{family}: no own rule belongs to this family",
                          f"Remove areas.{family} from handbook.toml, or add a rule of that family in rules/.")

    def _load_amendments(self):
        """amend/<ID>.<lang>.md: the organisation's additions to catalogue rules, one file per rule and
        language, canonical in the handbook's language and falling back like own rules
        (spec/profiles.md, amendments)."""
        f, root = self.findings, self.dir / "amend"
        if not root.is_dir():
            return
        found, language = {}, self.profile["standard"]["language"]
        spec = spec_doc("profiles.md", "amendments")
        for path in sorted(path for path in root.iterdir() if not path.name.startswith(".")):
            where, match = self.rel(path), RULE_FILE.match(path.name)  # hidden files, such as a lint setting, stay
            if not path.is_file() or not match or not RULE_ID.match(match["id"]):
                f.error(where, "amendments are files amend/<ID>.<lang>.md",
                        f"Rename it to amend/<ID>.<lang>.md, such as amend/DEP-1.{language}.md in the handbook's "
                        "language, or move it out of amend/.")
                continue
            try:
                meta, body = parse_amendment_file(path)
            except (OSError, UnicodeDecodeError):
                f.error(where, "is not a readable UTF-8 text", f"Save {where} as UTF-8 text.")
                continue
            except ValueError as error:
                f.error(where, str(error), AMENDMENT_HINT.format(where=where, spec=spec))
                continue
            if not self.validate("amendment.schema.json", meta, where):
                continue
            if meta["rule"] != match["id"]:
                f.error(where, f"rule {meta['rule']} does not match the file name",
                        f'Set rule = "{match["id"]}" in the front matter of {where}, or rename the file.')
                continue
            found.setdefault(match["id"], {})[match["lang"]] = (where, meta, body)
            self.amendment_texts.append((where, "\n".join([str(meta.get("short", "")), body])))
        for rule_id, files in found.items():
            first = next(iter(files.values()))[0]
            rule = self.rules.get(rule_id)
            if rule is not None and rule.origin == "own":
                f.error(first, f"{rule_id} is an own rule of the organisation, which changes its text in the rule "
                        "itself", f"Write the addition into {self.rel(rule.path)} and remove "
                        f"{', '.join(where for where, _, _ in files.values())}.")
                continue
            rule = self.handbook_rule(rule_id, first, entry="the file")
            if rule is None:
                continue
            lang = next((lang for lang in candidates(language) if lang in files),
                        next(iter(files)) if len(files) == 1 else None)
            if lang is None:
                f.error(first, f"the amendment of {rule_id} has files in {', '.join(files)}, but none in the "
                        f"handbook's language {language} or in {CANONICAL}",
                        f"Write the amendment in the handbook's language as amend/{rule_id}.{language}.md, with "
                        "applies_to and widen if it has them.")
                continue
            where, meta, body = files[lang]
            if lang != language:
                f.note(where, f"no '{language}' text of the amendment of {rule_id}, using '{lang}'")
            for other, (path, other_meta, other_body) in files.items():
                extra = sorted(set(other_meta) - {"rule", "short"})
                if other != lang and extra:
                    f.error(path, f"{', '.join(extra)}: only the canonical file of an amendment, {where}, says where "
                            "it applies", f"Remove {', '.join(extra)} from the front matter of {path}; the file in the "
                            "handbook's language carries them.")
                if not other_body and not other_meta.get("short") and (other != lang or "widen" not in meta):
                    f.error(path, "has no text below its front matter",
                            f"Write the addition to {rule_id} below the front matter of {path}, or remove the file"
                            + (" (an amendment without text only widens where the rule applies, with widen)."
                               if other == lang else "."))
            if "widen" in meta and not self._widen(rule, meta["widen"], where):
                continue
            scope = meta.get("applies_to")
            if scope and (body or meta.get("short")):
                own = rule.meta["applies_to"]
                outside = {key: [value for value in scope[key] if "all" not in own[key] and value not in own[key]]
                           for key in ("kind", "visibility")}
                if any(outside.values()):
                    named = "; ".join(", ".join(values) for values in outside.values() if values)
                    f.error(where, f"applies_to names {named}, where {rule_id} does not apply; the text of an "
                            "amendment applies only where its rule does",
                            f"Name in applies_to of {where} only kinds and visibility the rule applies to "
                            f"({'; '.join(', '.join(own[key]) for key in ('kind', 'visibility'))}), or widen the "
                            "rule with widen.")
                    continue
            short = (meta.get("short") or "").strip()
            if "short" in meta and not short:
                f.error(where, "short is empty", f"Write in short of {where} the addition in one line, or leave it out.")
            if (body or short) and rule.level == "MUST":
                f.note(where, f"{rule_id} is a MUST rule: its amendment may only add obligations; loosening the "
                       "rule needs an exception in exceptions.toml")
            self.amendments[rule_id] = {"file": where, "language": lang, "text": body,
                                        **({"short": short} if short else {}),
                                        **({"applies_to": scope} if scope and (body or short) else {})}

    def _widen(self, rule, wider, where):
        """widen of an amendment: the rule then applies to more repositories, never to fewer. Returns
        whether the scope was accepted."""
        own = rule.meta["applies_to"]

        def covers(new, old):
            return "all" in new or ("all" not in old and set(old) <= set(new))

        narrower = [key for key in ("kind", "visibility") if not covers(wider[key], own[key])]
        if narrower:
            self.findings.error(where, f"widen leaves out {' and '.join(narrower)} the rule applies to "
                                f"({'; '.join(', '.join(own[key]) for key in narrower)}); a narrower scope is a "
                                "deviation", f"Give widen in {where} every kind and visibility of {rule.id} and "
                                "more, or record the deviation in exceptions.toml.")
            return False
        widened = {key: ["all"] if "all" in wider[key] else list(dict.fromkeys([*own[key], *wider[key]]))
                   for key in ("kind", "visibility")}
        rule.meta = {**rule.meta, "applies_to": widened}
        self.findings.note(where, "widens where the rule applies to " + "; ".join(
            f"{key} {', '.join(values)}" for key, values in widened.items()))
        return True

    def _check_kit(self):
        """Parameters, implemented and replaced components, licences and target paths of the kit."""
        f = self.findings
        for cid in sorted(self.kit_deselected()):
            component = self.components.get(cid)
            if component is None or component.origin != "catalogue":
                f.error("handbook.toml", f"kit.deselect: {cid} is not a component of the catalogue",
                        f"Correct or remove {cid} in kit.deselect of handbook.toml; an own component is left "
                        "out by removing its folder from kit/.")
            else:
                f.note("handbook.toml", f"kit.deselect: the catalogue component {cid} is left out of the handbook")
                must = [rule for rule in component.meta.get("implements", []) if rule in self.rules
                        and self.in_handbook(self.rules[rule]) and self.rules[rule].level == "MUST"]
                if component.meta["kind"] == "check" and must and component.meta["pack"] in self.packs:
                    f.warning("handbook.toml", f"kit.deselect: without the check {cid}, nothing checks the MUST "
                              f"rule {', '.join(must)}; deselecting is no deviation, but the rule still holds",
                              f"Keep {cid}, or check {', '.join(must)} another way, such as an own check in kit/.")
        chosen = {component.id for component in self.kit_components()}
        for cid in self.kit_strict():
            component = self.components.get(cid)
            if component is None:
                f.error("handbook.toml", f"kit.strict: {cid} is not a component of the catalogue",
                        f"Correct or remove {cid} in kit.strict of handbook.toml.")
            elif component.origin != "catalogue":
                f.error("handbook.toml", f"kit.strict: {cid} is an own component, which says its level itself",
                        f'Remove {cid} from kit.strict of handbook.toml and set level = "error" in '
                        f"{self.rel(component.folder / 'component.toml')}.")
            elif component.meta["kind"] != "check":
                f.error("handbook.toml", f"kit.strict: {cid} is a component of kind {component.meta['kind']}, not "
                        "a check", f"Remove {cid} from kit.strict of handbook.toml; only checks report findings.")
            elif cid not in chosen:
                f.error("handbook.toml", f"kit.strict: the check {cid} is not part of this handbook (its pack "
                        f"'{component.meta['pack']}' is not adopted, or kit.deselect leaves it out)",
                        f"Remove {cid} from kit.strict of handbook.toml, or adopt the pack "
                        f"'{component.meta['pack']}' and keep the check.")
            else:
                f.note("handbook.toml", f'kit.strict: the errors of the check {cid} count like level = "error", '
                       "also about SHOULD rules")
        replacing = {}
        for component in self.components.values():
            where = self.rel(component.folder / "component.toml")
            allowed = self.rule_params | set(component.meta.get("options", {})) | set(BUILTIN_PARAMS)
            texts = [target["path"] for target in component.meta.get("targets", []) if "path" in target]
            for source in component.meta.get("templated", []):
                for path in [component.folder / source, *component.variants(source).values()]:
                    try:
                        texts.append(path.read_text(encoding="utf-8"))
                    except (OSError, UnicodeDecodeError):
                        f.error(where, f"templated file {self.rel(path)} is not UTF-8 text",
                                f"Save {self.rel(path)} as UTF-8, or remove it from templated in {where}.")
            for name in sorted({n for text in texts for n in PARAM.findall(text)} - allowed):
                if name in self.declared:
                    f.error(where, f"{{{{{name}}}}} is an option of another component; a component uses "
                            "only parameters of rules and its own options",
                            f"Declare [options.{name}] in {where} with the same default and enum, or remove "
                            f"{{{{{name}}}}}.")
                else:
                    f.error(where, f"unknown parameter {{{{{name}}}}}; declare it under [options]",
                            f"Declare [options.{name}] with description and default in {where}, or remove "
                            f"{{{{{name}}}}}.")
            for rule_id in component.meta.get("implements", []):
                if rule_id not in self.rules:
                    f.error(where, f"implements {rule_id}, which is not a rule of the catalogue or of the profile",
                            f"Correct or remove {rule_id} in implements of {where}.")
            if component.delivery == "fetched" and any("path" in t for t in component.meta.get("targets", [])):
                f.error(where, "delivery fetched: a target names only its source, because the file stays in the "
                        "release for tools that fetch it from there",
                        f"Remove path from the targets in {where}, or choose the delivery reference or scaffold.")
            replaced = component.meta.get("replaces")
            if replaced and component.origin == "own":
                other = self.components.get(replaced)
                if other is not None and other.delivery == "fetched":
                    f.error(where, f"replaces {replaced}, whose delivery is fetched: tools find its file under the "
                            "catalogue component's ID in the release, so it cannot be replaced",
                            f"Remove replaces from {where}; to use an own file, deselect {replaced} in [kit] of "
                            "handbook.toml together with the components that point to it, and ship your own.")
                elif other is not None and component.delivery == "fetched":
                    f.error(where, f"replaces {replaced}, but its own delivery is fetched, which delivers nothing into "
                            "repositories, so it cannot take the place of another component",
                            f"Give {where} the delivery of {replaced} ({other.delivery}), or remove replaces.")
                elif other is None or other.origin != "catalogue":
                    f.error(where, f"replaces {replaced}, which is not a component of the catalogue",
                            f"Set replaces in {where} to the ID of a catalogue component, or remove it.")
                elif other.meta["pack"] not in self.packs:
                    f.error(where, f"replaces {replaced}, which is not part of this handbook: its pack "
                            f"'{other.meta['pack']}' is not adopted",
                            f"Add '{other.meta['pack']}' to packs in handbook.toml, or remove replaces from {where}.")
                elif replaced in self.kit_deselected():
                    f.error(where, f"replaces {replaced}, which kit.deselect in handbook.toml leaves out",
                            f"Remove {replaced} from kit.deselect in handbook.toml, or remove replaces from {where}.")
                elif replaced in replacing:
                    f.error(where, f"replaces {replaced}, which {replacing[replaced]} replaces already",
                            f"Keep one replacement of {replaced}; remove replaces from the other component.")
                else:
                    replacing[replaced] = component.id
                    mine = sorted(str(path) for _, path in self.targets(component))
                    theirs = sorted(str(path) for _, path in self.targets(other))
                    if mine != theirs:
                        f.error(where, f"replaces {replaced}, so it delivers the same targets: "
                                + ", ".join(map(str, theirs)),
                                f"Give the targets in {where} exactly these paths.")
                    else:
                        f.note(where, f"replaces the catalogue component {replaced}")
        paths, generated = {}, self.generated_paths()
        base = self.handbook_dir().rstrip("/")
        for component in self.kit_components():
            where = self.rel(component.folder / "component.toml")
            allowed = self.rule_params | set(component.meta.get("options", {})) | set(BUILTIN_PARAMS)
            for (_, path), target in zip(self.targets(component),
                                         [t for t in component.meta.get("targets", []) if "path" in t]):
                if set(PARAM.findall(target["path"])) - allowed:
                    continue  # reported above
                if "release" in target and target["release"] not in generated:
                    f.error(where, f"release {target['release']} is not a file the build writes for this "
                            "handbook, such as agents/handbook.md",
                            f"Set release in the target of {where} to a file the build writes, such as "
                            "agents/handbook.md or agents/<area>.md of an area with rules.")
                if path is None:
                    f.error(where, f"target {target['path']} becomes {self.fill(target['path'])}, which "
                            "leaves the repository",
                            f"Change the path of the target in {where}, or the parameter it uses in [params] "
                            "of handbook.toml, so that it stays inside the repository.")
                elif reserved_target(path, base):
                    f.error(where, f"target {path} lies in .git/ or in the handbook folder {base}/",
                            f"Choose a target path in {where} outside .git/ and {base}/.")
                elif path in paths:
                    f.error(where, f"target {path} is also a target of {paths[path]}",
                            f"Give the target in {where} another path, or replace {paths[path]} instead.")
                else:
                    paths[path] = component.id

    def _check_locales(self):
        """The organisation's locales/<lang>.toml: known keys and the same placeholders as English."""
        f, root = self.findings, self.dir / "locales"
        if not root.is_dir():
            return
        base = tomllib.loads((self.source / "locales" / f"{CANONICAL}.toml").read_text(encoding="utf-8"))
        for path in sorted(root.iterdir()):
            where = self.rel(path)
            if path.suffix != ".toml" or not LANG.match(path.stem):
                f.error(where, "own labels are named locales/<lang>.toml with a BCP 47 language tag",
                        "Rename the file to locales/<lang>.toml, for example locales/fr.toml, or move it out "
                        "of locales/.")
                continue
            labels = read_toml(path, f, where)
            for key, value in (labels or {}).items():
                if key not in base:
                    f.warning(where, f"{key}: not a label of the catalogue; it is never used",
                              f"Remove {key} from {where}, or correct it to a key of the catalogue's "
                              "locales/en.toml.")
                elif not isinstance(value, str):
                    f.error(where, f"{key}: a label is a text", f"Write {key} in {where} as a quoted text.")
                elif not placeholders(value) <= placeholders(base[key]):
                    unknown = ", ".join(sorted(placeholders(value) - placeholders(base[key])))
                    f.error(where, f"{key}: unknown placeholder {unknown}",
                            f"Use only the placeholders of {key} in the catalogue's locales/en.toml in {where}.")

    def licence_text(self, licence, own):
        """The text of a licence: from the organisation's LICENSES/ for own texts, else the catalogue's."""
        for folder in [*([self.dir / "LICENSES"] if own else []), self.source / "LICENSES"]:
            if (folder / f"{licence}.txt").is_file():
                return folder / f"{licence}.txt"
        return None

    def _check_licences(self):
        f = self.findings
        if not self.licence_text(CATALOGUE_LICENCE, own=False):
            f.error("handbook.toml", f"standard.source: no LICENSES/{CATALOGUE_LICENCE}.txt, the "
                    "licence text of the catalogue", CATALOGUE_HINT)
        licence = self.profile["organisation"]["licence"]
        text = self.licence_text(licence, own=True)
        if not text:
            f.error("handbook.toml", f"organisation.licence: LICENSES/{licence}.txt is missing",
                    f"Add the text of {licence} as LICENSES/{licence}.txt next to handbook.toml (an SPDX "
                    "licence's text is at https://spdx.org/licenses/), or correct organisation.licence.")
        elif text.read_bytes().startswith(PLACEHOLDER.encode()):
            f.warning(self.rel(text), "is the placeholder that handbook.py init wrote, not a licence text",
                      f"Replace LICENSES/{licence}.txt with the terms of {licence} that the organisation chose.")
        for component in self.components.values():
            where, licence = self.rel(component.folder / "component.toml"), component.meta.get("licence")
            if not component.sources():
                if licence:
                    f.error(where, "licence: the component has no files of its own; the release files it "
                            "links carry the release's licence, so leave licence out",
                            f"Remove licence from {where}.")
            elif not licence:
                f.error(where, "licence: a component with files of its own names their licence",
                        f'Add licence = "<SPDX identifier>" to {where}, such as "CC0-1.0" for a scaffold template.')
            elif component in self.kit_components() and not self.licence_text(licence, own=component.origin == "own"):
                f.error(where, f"licence: LICENSES/{licence}.txt is missing",
                        f"Add the text of {licence} as LICENSES/{licence}.txt next to handbook.toml.")

    def _check_deviations(self):
        """exceptions.toml: explanations for SHOULD rules and light exceptions for MUST rules, whose
        reasons are not empty; a newer revision of the rule asks for a review, and both still count."""
        f = self.findings
        for kind in ("explanation", "exception"):
            for index, entry in enumerate(self.deviations.get(kind, [])):
                where = f"exceptions.toml: {kind} {entry['rule']}"
                rule = self.handbook_rule(entry["rule"], where)
                if rule and kind == "explanation" and rule.level != "SHOULD":
                    note = "; a MUST rule needs an exception" if rule.level == "MUST" else ""
                    fix = ("Record it as an [[exception]] with rule, scope and reason in exceptions.toml instead."
                           if rule.level == "MUST" else
                           "Remove the entry from exceptions.toml; a MAY rule needs no explanation.")
                    f.error(where, f"{rule.id} is a {rule.level} rule, explanations are for SHOULD rules{note}", fix)
                if rule and kind == "exception" and rule.level != "MUST":
                    fix = ("Record it as an [[explanation]] with rule, scope and reason in exceptions.toml instead."
                           if rule.level == "SHOULD" else
                           "Remove the entry from exceptions.toml; a MAY rule needs no exception.")
                    f.error(where, f"{rule.id} is a {rule.level} rule, exceptions are for MUST rules"
                            + ("; a SHOULD rule needs an explanation" if rule.level == "SHOULD" else ""), fix)
                checks = {c.id: c.meta for c in self.kit_components()}
                for cid in entry.get("checks", []):
                    meta = checks.get(cid, {})
                    if meta.get("kind") != "check" or entry["rule"] not in meta.get("implements", []):
                        f.error(where, f"checks names {cid}, which is no check of this handbook that implements "
                                f"{entry['rule']}", f"Name in checks of the explanation of {entry['rule']} in "
                                "exceptions.toml only checks whose implements lists the rule, or remove checks.")
                if not entry["reason"].strip():
                    f.error(where, "the reason is empty",
                            f"Write in reason of the {kind} of {entry['rule']} in exceptions.toml why the "
                            "organisation departs from the rule.")
                if "granted" in entry and "expires" in entry and as_date(entry["expires"]) <= as_date(entry["granted"]):
                    f.error(where, "expires must be later than granted",
                            f"Set expires of the exception of {entry['rule']} in exceptions.toml to a date after "
                            f"granted ({entry['granted']}), or leave expires out.")
                revision = entry.get("revision")
                if rule and revision is not None and revision > rule.revision:
                    f.error(where, f"revision {revision} does not exist; the rule is at revision {rule.revision}",
                            f"Set revision = {rule.revision} for the {kind} of {rule.id} in exceptions.toml, or "
                            "leave revision out.")
                elif rule and revision is not None and revision < rule.revision:
                    f.warning(where, f"given for revision {revision}; review it against revision {rule.revision}",
                              f"Review the {kind} against revision {rule.revision} of {rule.id} and set "
                              f"revision = {rule.revision} in exceptions.toml; until then it still counts.",
                              code=f"review:{kind}:{index}")
        for rule in self.handbook_rules():
            if "must_from" not in rule.meta:
                continue
            of = "the catalogue" if rule.origin == "catalogue" else "the handbook"
            message = f"{rule.id} becomes a MUST rule in version {rule.meta['must_from']} of {of}"
            if self.explanations_for(rule.id):
                f.warning(f"exceptions.toml: explanation {rule.id}", f"{message}; then an explanation is no "
                          "longer enough", f"Follow {rule.id} before updating to {rule.meta['must_from']}, or "
                          "prepare an [[exception]] with approver and expiry in exceptions.toml.")
            else:
                f.note(self.rel(rule.path), message)

    def _check_audiences(self):
        """The emoji legend of the pages for people, and own texts without emojis, which the files for
        agents never carry."""
        f, legend = self.findings, self.setting("docs", "emoji", {})
        rules = self.handbook_rules()
        areas = self.area_keys(rules)
        known = {*areas, *LEGEND_PLACES, *self.pages, "handbook", "MUST", "SHOULD", "MAY", *(rule.id for rule in rules)}
        for key, value in legend.items():
            if key not in known:
                f.error("handbook.toml", f"settings.docs.emoji.{key}: not an area with rules, an own page, a rule of "
                        "the handbook, a level, handbook, deviations, exceptions or explanations",
                        f"Correct or remove settings.docs.emoji.{key} in handbook.toml; the areas are "
                        f"{', '.join(areas)}.")
            elif not ONE_EMOJI.match(value):
                f.error("handbook.toml", f"settings.docs.emoji.{key}: '{value}' is not one emoji",
                        f'Write one emoji as settings.docs.emoji.{key} in handbook.toml, such as "🔒".')
        source = ("settings.docs.emoji_style" if "emoji_style" in self.profile.get("settings", {}).get("docs", {})
                  else "params.emoji_style")
        if self.docs_emoji_style() == "guided":
            places = [key for key in [*areas, *LEGEND_PLACES] if key not in legend]
            places += sorted({rule.level for rule in rules if rule.id not in legend and rule.level not in legend})
            if places:
                f.warning("handbook.toml", f"{source} is guided, but the legend has no emoji for "
                          + ", ".join(places),
                          "Add an emoji for each of them to settings.docs.emoji in handbook.toml (a rule takes "
                          "the emoji of its ID, else of its level).")
        elif legend:
            f.warning("handbook.toml", f"settings.docs.emoji is not used, because {source} is none",
                      'Set emoji_style = "guided" in [params] of handbook.toml (rule DOC-3) or under '
                      "[settings.docs] for the generated pages only, or remove the legend.")
        # Files for agents never carry emojis: every own text that reaches agents/ is free of them.
        # Why sections reach only the pages for people, which take emojis from the legend, not from
        # running text.
        hint = ("Remove the emoji from {where}: the files for agents carry none, and the pages for people take "
                "theirs from settings.docs.emoji in handbook.toml; with emoji_style guided, an emoji may lead a "
                "list item or stand in a table cell, and one in a code span is text.")
        guided = self.docs_emoji_style() == "guided"

        def running(text):
            """The lines with an emoji in running text: not in code, and under guided not the emoji that
            leads a list item or fills a table cell, which the pages for people keep and the files for
            agents drop."""
            return emoji_lines(text, decorated=guided)

        def report(where, texts, why=""):
            if any(running(text) for text in texts):
                f.error(where, "holds an emoji, which the files for agents never carry", hint.format(where=where))
            elif running(why):
                f.warning(where, "holds an emoji in its Why section, running text of the pages for people",
                          hint.format(where=where))

        for rule in self.rules.values():
            variants = []
            if rule.origin == "own":
                variants = [(rule.path, rule.meta, rule.sections)]
                variants += [(rule.path.with_name(f"{rule.id}.{lang}.md"), meta, sections)
                             for lang, (meta, sections) in rule.translations.items()]
            variants += [(self.dir / "translations" / lang / rule.family.lower() / f"{rule.id}.{lang}.md", meta,
                          sections) for lang, (meta, sections) in rule.own_translations.items()]
            for path, meta, sections in variants:
                report(self.rel(path), [meta.get("title", ""), meta.get("short", ""),
                                        *(text for name, text in sections.items() if name != "Why")],
                       sections.get("Why", ""))
        for where, text in self.amendment_texts:
            report(where, [text])
        for entry in self.deviations.get("explanation", []):
            report(f"exceptions.toml: explanation {entry['rule']}", [entry["reason"]])
        for family, value in self.profile.get("areas", {}).items():
            report(f"handbook.toml: areas.{family}", list(value.get("title", {}).values()) if isinstance(value, dict)
                   else [])
        for key, (_, text) in self.pages.items():
            report(f"pages/{key}.md", [text])
        own = self.dir / "locales"
        for path in sorted(own.glob("*.toml")) if own.is_dir() else []:
            try:
                labels = tomllib.loads(path.read_text(encoding="utf-8"))
            except (OSError, tomllib.TOMLDecodeError):
                continue  # reported by the check of the labels
            report(self.rel(path), [value for value in labels.values() if isinstance(value, str)])

    def _check_core_size(self):
        """The optional budget of the agents' core (settings.core.max_lines and max_words)."""
        limits = {unit: self.setting("core", f"max_{unit}", None) for unit in ("lines", "words")}
        if not any(limits.values()) or self.findings.count("error"):
            return
        saved, self.findings = self.findings, Findings()  # fallbacks are reported by the build
        try:
            self.text = self.locale(self.findings)
            core = self.render_handbook(self.handbook_rules())
        finally:
            self.findings, self._localised = saved, {}
        size = {"lines": core.count("\n"), "words": len(core.split())}
        self.findings.note("agents/handbook.md", f"the agents' core has {size['lines']} lines and {size['words']} words")
        for unit, limit in limits.items():
            if limit and size[unit] > limit:
                self.findings.error("agents/handbook.md", f"the agents' core has {size[unit]} {unit}, more than "
                                    f"settings.core.max_{unit} ({limit})",
                                    "Shorten the core: shorten the short texts of the own rules, leave out "
                                    "packs you do not need, or raise "
                                    f"settings.core.max_{unit} in handbook.toml.")

    # The rules of the handbook, in output order

    def area_keys(self, rules):
        used = {rule.area for rule in rules}
        catalogue = [key for key in self.catalog.get("areas", {}) if key in used]
        others = sorted(used - set(catalogue) - {"own"})
        return catalogue + others + (["own"] if "own" in used else [])

    def sort_key(self, rule):
        family = (0, self.families.index(rule.family), "") if rule.family in self.families else (1, 0, rule.family)
        return (family, rule.id.startswith("X-"), rule.number)

    def handbook_rules(self):
        rules = [rule for rule in self.rules.values() if self.in_handbook(rule)]
        order = {key: i for i, key in enumerate(self.area_keys(rules))}
        return sorted(rules, key=lambda rule: (order[rule.area], self.sort_key(rule)))

    def exceptions_for(self, rule_id):
        return [e for e in self.deviations.get("exception", []) if e["rule"] == rule_id]

    def explanations_for(self, rule_id):
        return [e for e in self.deviations.get("explanation", []) if e["rule"] == rule_id]

    # Building

    def localised(self, rule):
        """(language, title, short, sections) in the profile's language, parameters filled in."""
        if rule.id not in self._localised:
            lang = self.profile["standard"]["language"]
            used, meta, sections = rule.lang, rule.meta, rule.sections
            for candidate in [*candidates(lang), rule.lang]:
                if candidate == rule.lang:
                    break
                found = rule.own_translations.get(candidate) or rule.translations.get(candidate)
                if found:
                    translated, sections = found
                    used, meta = candidate, {**rule.meta, **translated}
                    break
            if used != lang:
                self.findings.note(self.rel(rule.path), f"no '{lang}' translation, using '{used}'")
            values = {**self.param_values(rule), **{name: self.builtin(name) for name in BUILTIN_PARAMS}}

            def fill(text):
                return PARAM.sub(lambda m: str(values[m[1].strip()]), text)

            self._localised[rule.id] = (
                used,
                fill(meta["title"]),
                fill(meta["short"]),
                {name: fill(text) for name, text in sections.items()},
            )
        return self._localised[rule.id]

    def area_title(self, area):
        """The title of an area in the handbook's language: the organisation's, else the catalogue's."""
        own, catalogue = self.own_area_titles.get(area, {}), self.catalog.get("areas", {}).get(area, {}).get("title", {})
        for lang in candidates(self.profile["standard"]["language"]):
            for titles in (own, catalogue):
                if lang in titles:
                    return titles[lang]
        return self.text("own_area") if area == "own" else area.replace("-", " ").capitalize()

    def scope_text(self, scope):
        return self.text("scope_all") if scope == "*" else ", ".join(f"`{s}`" for s in scope)

    def setting(self, group, key, default):
        """A value of [settings.<group>] in handbook.toml, such as settings.core.form."""
        return self.profile.get("settings", {}).get(group, {}).get(key, default)

    def docs_emoji_style(self):
        """settings.docs.emoji_style, by default the organisation's parameter emoji_style (rule DOC-3), so
        that one value governs the pages people write and the pages the build writes."""
        return self.setting("docs", "emoji_style", self.param("emoji_style", "none"))

    def emoji(self, *keys):
        """The emoji of the legend for the first of keys that has one, followed by a space, on a page
        for people with emoji_style guided; otherwise nothing."""
        if self.docs_emoji_style() != "guided":
            return ""
        legend = self.setting("docs", "emoji", {})
        return next((f"{legend[key]} " for key in keys if key in legend), "")

    def document(self, blocks, audience):
        """A generated Markdown file for agents or for people (docs)."""
        header = self.text(
            "managed",
            organisation=self.organisation,
            release=self.release["name"],
            version=self.release["version"],
        )
        text = "\n\n".join([f"<!-- {header} -->", *blocks])
        if audience == "agents":
            text = without_decoration(text)
        text = "\n".join(line.rstrip() for line in text.split("\n"))
        return re.sub(r"\n{3,}", "\n\n", text).strip("\n") + "\n"

    def explained_scopes(self, rule):
        return ", ".join(self.scope_text(entry["scope"]) for entry in self.explanations_for(rule.id))

    def amendment_label(self, amendment, key, **values):
        """The label of an amendment (key amendment, or amended_mark with its path), naming the kinds and
        visibility its text is for when it says so."""
        scope = amendment.get("applies_to") or {"kind": ["all"], "visibility": ["all"]}
        kinds, visibility = (", ".join(scope[key]) if scope[key] != ["all"] else None for key in ("kind", "visibility"))
        if kinds or visibility:  # "for repositories of kind infra", never mistaken for a repository's name
            which = ("amendment_scope_both" if kinds and visibility else
                     "amendment_scope_kind" if kinds else "amendment_scope_visibility")
            return self.text(f"{key}_for", organisation=self.organisation,
                             scope=self.text(which, kinds=kinds or "", visibility=visibility or ""), **values)
        return self.text(key, organisation=self.organisation, **values)

    def render_amendment(self, rule, depth):
        """The blocks of the organisation's amendment of a rule, below its Rule section."""
        amendment = self.amendments.get(rule.id)
        if not amendment or not (amendment["text"] or amendment.get("short")):
            return []
        label = f"**{self.amendment_label(amendment, 'amendment')}:**"
        text = shift_headings(amendment["text"] or amendment["short"], depth - 1)
        if re.match(r"^(\s|[-*+>|#]|[0-9]+[.)]\s|```|~~~|<)", text):  # not a paragraph: the label stands alone
            return [label, text]
        return [f"{label} {text}"]

    def render_rule(self, rule, depth, audience):
        """The blocks of one rule; pages for people (docs) carry the Why sections, a stable anchor and
        the emoji of the legend in a second-level heading."""
        _, title, short, sections = self.localised(rule)
        t, mark, docs = self.text, "#" * depth, audience == "docs"
        emoji = self.emoji(rule.id, rule.level) if docs and depth == 2 else ""
        blocks = [f'<a id="{rule.id.lower()}"></a>'] if docs else []
        blocks += [f"{mark} {emoji}{rule.id} ({rule.level}): {title}", f"**{t('short')}:** {short}"]
        applies = rule.meta["applies_to"]
        limits = [values for values in (applies["kind"], applies["visibility"]) if values != ["all"]]
        if limits:
            blocks.append(f"**{t('applies_to')}:** " + "; ".join(", ".join(v) for v in limits))
        if rule.meta["status"] == "deprecated":
            blocks.append("*" + t("deprecated", replaced_by=", ".join(rule.meta["replaced_by"])) + "*")
        if "must_from" in rule.meta:
            blocks.append("*" + t("must_from", version=rule.meta["must_from"]) + "*")
        for entry in self.explanations_for(rule.id):
            blocks.append("*" + t("explained", scope=self.scope_text(entry["scope"]), reason=entry["reason"].strip())
                          + "*")
        for name in SECTIONS:
            if name not in sections or (name == "Why" and not docs):
                continue
            blocks += [f"{mark}# {t(name.lower())}", shift_headings(sections[name], depth - 1)]
            if name == "Rule":
                blocks += self.render_amendment(rule, depth)
        return blocks

    def render_handbook(self, rules):
        """The agents' core: one line for every rule, by area, each area naming its file."""
        t, base = self.text, self.handbook_dir()
        blocks = [
            f"# {t('handbook', organisation=self.organisation)}",
            t("handbook_intro", deviations=f"{base}docs/deviations.md"),
        ]
        if self.pages:
            blocks.append(t("handbook_pages", pages=", ".join(f"`{base}agents/{key}.md`" for key in self.pages)))
        if rules:
            blocks.append(f"## {t('all_rules')}")

        def line(rule):
            scopes = self.explained_scopes(rule)
            mark = f", {t('explained_mark', scope=scopes)}" if scopes else ""
            amendment = self.amendments.get(rule.id) or {}
            added = (" " + t("amendment_short", organisation=self.organisation, short=amendment["short"])
                     if amendment.get("short") else "")
            amended = (" *(" + self.amendment_label(amendment, "amended_mark", path=f"{base}agents/{rule.area}.md")
                       + ")*" if amendment.get("text") or amendment.get("short") else "")
            return f"- **{rule.id}** ({rule.level}{mark}): {self.localised(rule)[2]}{added}{amended}"

        for area in self.area_keys(rules):  # two lines per area besides its rules: heading and blank line
            lines = [line(rule) for rule in rules if rule.area == area]
            blocks += [f"### {self.area_title(area)} ({t('full_text', path=f'{base}agents/{area}.md')})",
                       "\n".join(lines)]
        return self.document(blocks, "agents")

    def render_deviations(self):
        t = self.text
        blocks = [f"# {self.emoji('deviations')}{t('deviations', organisation=self.organisation)}",
                  t("deviations_intro")]
        order = {rule.id: i for i, rule in enumerate(self.handbook_rules())}

        def entries(kind):
            items = self.deviations.get(kind, [])
            return sorted(items, key=lambda e: order.get(e["rule"], len(order)))

        fields = ("reason", "risk", "mitigation", "approver", "granted", "expires", "target", "revision")
        for kind, title in (("exception", "exceptions"), ("explanation", "explanations")):
            blocks.append(f"## {self.emoji(title)}{t(title)}")
            items = entries(kind)
            for entry in items:
                rule = self.rules[entry["rule"]]
                lines = [f"- {t('scope')}: {self.scope_text(entry['scope'])}"]
                lines += [f"- {t('given_for' if key == 'revision' and kind == 'explanation' else key)}: {entry[key]}"
                          for key in fields if key in entry]
                if entry.get("revision", rule.revision) < rule.revision:
                    lines.append("- **" + t("review_revision", granted=entry["revision"], current=rule.revision) + "**")
                blocks += [f"### {rule.id}: {self.localised(rule)[1]}", "\n".join(lines)]
            if not items:
                blocks.append(t("none"))
        return self.document(blocks, "docs")

    def render_overview(self, rules):
        """docs/handbook.md, the overview for people: the areas with their rules, the deviations, the own
        pages and, with emoji_style guided, the legend of the emojis."""
        t, organisation = self.text, self.organisation
        blocks = [f"# {self.emoji('handbook')}{t('handbook', organisation=organisation)}", t("overview_intro")]
        areas = [f"- [{self.area_title(area)}]({area}.md): "
                 + t("overview_rules", count=sum(1 for rule in rules if rule.area == area))
                 for area in self.area_keys(rules)]
        areas.append(f"- [{t('deviations', organisation=organisation)}](deviations.md)")
        blocks += [f"## {t('overview_areas')}", "\n".join(areas)]
        if self.pages:
            blocks += [f"## {t('overview_pages')}",
                       "\n".join(f"- [{title}]({key}.md)" for key, (title, _) in self.pages.items())]
        legend = self.setting("docs", "emoji", {})
        if self.docs_emoji_style() == "guided" and legend:
            titles = {rule.id: f"{rule.id}: {self.localised(rule)[1]}" for rule in rules}
            names = {"handbook": t("handbook", organisation=organisation),
                     "deviations": t("deviations", organisation=organisation), "exceptions": t("exceptions"),
                     "explanations": t("explanations"),
                     **{key: title for key, (title, _) in self.pages.items()}}
            rows = [[emoji, names.get(key) or titles.get(key) or (key if key in ("MUST", "SHOULD", "MAY")
                                                                    else self.area_title(key))]
                    for key, emoji in legend.items()]
            blocks += [f"## {t('overview_legend')}", table([t("overview_emoji"), t("overview_meaning")], rows)]
        return self.document(blocks, "docs")

    def render_rules_json(self, rules):
        entries = []
        for rule in rules:
            lang, title, short, _ = self.localised(rule)
            deviations = [{"type": "explanation", **e} for e in self.explanations_for(rule.id)]
            for entry in self.exceptions_for(rule.id):
                current = entry.get("revision", rule.revision) == rule.revision
                deviations.append({"type": "exception", **entry, "for_current_revision": current})
            entries.append({
                "id": rule.id,
                "origin": rule.origin,
                "catalogue_version": self.catalogue_version if rule.origin == "catalogue" else None,
                "pack": rule.meta["pack"],
                "area": rule.area,
                "level": rule.level,
                "revision": rule.revision,
                "status": rule.meta["status"],
                "applies_to": rule.meta["applies_to"],
                "title": title,
                "short": short,
                "language": lang,
                "params": self.param_values(rule),
                "amendments": [{key: value for key, value in self.amendments[rule.id].items() if key != "file"}]
                if self.amendments.get(rule.id, {}).get("text") or self.amendments.get(rule.id, {}).get("short")
                else [],
                "deviations": deviations,
                **({"must_from": rule.meta["must_from"]} if "must_from" in rule.meta else {}),
            })
        data = {
            "organisation": self.organisation,
            "release": {"name": self.release["name"], "version": self.release["version"]},
            "standard": {"name": STANDARD, "version": self.catalogue_version},
            "language": self.profile["standard"]["language"],
            "packs": self.packs,
            "parameters": self.parameter_table(),
            "rules": entries,
        }
        return json.dumps(data, indent=2, ensure_ascii=False) + "\n"

    def render_kit(self):
        """The files of the kit components ({path: bytes}) and kit.json."""
        files, entries, lang = {}, [], self.profile["standard"]["language"]
        for component in self.kit_components():
            meta = component.meta
            for source in component.sources():
                used, path = component.variant(source, lang)
                if path.is_symlink() or not path.resolve().is_relative_to(component.folder.resolve()):
                    raise RuntimeError(f"{self.rel(path)}: a file of a kit component is a symbolic link or "
                                       "lies outside it; the build reads no link")
                if used != lang and component.variants(source):
                    self.findings.note(self.rel(path), f"no '{lang}' variant, using '{used}'")
                data = path.read_bytes()
                if source in meta.get("templated", []):
                    data = self.fill(data.decode("utf-8")).encode("utf-8")
                files[f"kit/{component.id}/{source}"] = data
                if source in meta.get("executable", []):
                    self.executable.add(f"kit/{component.id}/{source}")
            entry = {
                "id": component.id,
                "origin": component.origin,
                "kind": meta["kind"],
                "pack": meta["pack"],
                "description": meta["description"],
                "licence": meta.get("licence"),
                "applies_to": meta["applies_to"],
                "implements": meta.get("implements", []),
                "delivery": component.delivery,
                "options": {name: self.param(name, spec["default"]) for name, spec in meta.get("options", {}).items()},
                "targets": [{"source": source, "path": path} for source, path in self.targets(component)],
            }
            if "replaces" in meta:
                entry["replaces"] = meta["replaces"]
            if "run" in meta:
                entry["run"] = f"kit/{component.id}/{meta['run']}"
            entry.update({key: meta[key] for key in ("requirements", "network", "level") if key in meta})
            if component.id in self.kit_strict() and component.origin == "catalogue":
                entry["level"] = "error"  # the organisation counts the check's errors whatever the rule's level
            entries.append(entry)
        data = {
            "release": self.release,
            "standard": {"name": STANDARD, "version": self.catalogue_version},
            "handbook_dir": self.handbook_dir(),
            "components": entries,
        }
        if not self.validate("kit.schema.json", data, KIT_FILE):
            raise RuntimeError(f"the written {KIT_FILE} does not match kit.schema.json")
        files[KIT_FILE] = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        return files

    def render_licences(self):
        """The licence texts and a REUSE.toml, so the release is REUSE-compliant on its own."""
        licence = self.profile["organisation"]["licence"]
        texts = {CATALOGUE_LICENCE: self.licence_text(CATALOGUE_LICENCE, own=False),
                 licence: self.licence_text(licence, own=True)}
        attribution = (f"Open Conventions contributors: catalogue {STANDARD} {self.catalogue_version}, "
                       f"{STANDARD_URL}, {CATALOGUE_LICENCE}, adapted by {self.organisation}")
        mixed = CATALOGUE_LICENCE if licence == CATALOGUE_LICENCE else f"{CATALOGUE_LICENCE} AND {licence}"

        def annotation(paths, holders, spdx):
            return "\n".join([
                "[[annotations]]",
                f"path = {json.dumps(paths, ensure_ascii=False)}",
                f"SPDX-FileCopyrightText = {json.dumps(holders, ensure_ascii=False)}",
                f"SPDX-License-Identifier = {json.dumps(spdx)}",
            ])

        groups = {}  # (holder, licence) -> paths of the components with files
        base = f"Open Conventions contributors: catalogue {STANDARD} {self.catalogue_version}, {STANDARD_URL}"
        texts.setdefault(TOOLS_LICENCE, self.licence_text(TOOLS_LICENCE, own=False))
        groups[((base,), TOOLS_LICENCE)] = ["tools/**", "schemas/**"]
        for component in self.kit_components():
            if not component.sources():
                continue
            own, spdx = component.origin == "own", component.meta["licence"]
            texts.setdefault(spdx, self.licence_text(spdx, own=own))
            holders = tuple(self.copyright) if own else (base,)
            groups.setdefault((holders, spdx), []).append(f"kit/{component.id}/**")
        blocks = [
            f"# Licence information of the release {self.release['name']} {self.release['version']} "
            "(https://reuse.software),\n# written by the handbook build. It is based on the catalogue "
            f"of Open Conventions, {STANDARD} {self.catalogue_version}\n# ({STANDARD_URL}), "
            f"licensed {CATALOGUE_LICENCE}, and adapted by {self.organisation}.\nversion = 1",
            annotation("**", [attribution, *self.copyright], mixed),
        ]
        for (holders, spdx), paths in groups.items():
            blocks.append(annotation(paths, list(holders), spdx))
        files = {f"LICENSES/{spdx}.txt": path.read_bytes() for spdx, path in texts.items()}
        files["REUSE.toml"] = "\n\n".join(blocks) + "\n"
        return files

    def render(self):
        """Every file of the release except manifest.json and SHA256SUMS: {path: text or bytes}."""
        self.text = self.locale(self.findings)
        self.executable = set()
        rules = self.handbook_rules()
        files = {"agents/handbook.md": self.render_handbook(rules)}
        for area in self.area_keys(rules):
            in_area = [rule for rule in rules if rule.area == area]
            for folder in ("agents", "docs"):
                blocks = [f"# {self.emoji(area) if folder == 'docs' else ''}{self.area_title(area)}"]
                for rule in in_area:
                    blocks += self.render_rule(rule, 2, folder)
                files[f"{folder}/{area}.md"] = self.document(blocks, folder)
        files["docs/deviations.md"] = self.render_deviations()
        files["docs/handbook.md"] = self.render_overview(rules)
        for key, (_, text) in self.pages.items():
            for folder in ("agents", "docs"):
                page = text
                if folder == "docs" and self.emoji(key):  # the title of an own page takes its emoji, as an area's
                    page = f"# {self.emoji(key)}{text[2:]}"
                files[f"{folder}/{key}.md"] = self.document([page], folder)
        files["rules.json"] = self.render_rules_json(rules)
        for rel, text in files.items():  # whatever reached them, the files for agents carry no emoji
            if rel.startswith("agents/") and emoji_lines(text):
                self.findings.error(rel, "holds an emoji outside code, which the files for agents never carry",
                                    "Remove the emoji from the own text that the line comes from (an own rule, "
                                    "translation, page, amendment, explanation or label) in the handbook repository.")
        files.update(self.render_kit())
        files.update(self.render_tools())
        files.update(self.render_licences())
        return dict(sorted(files.items()))

    def render_tools(self):
        """handbook.py, oc_release.py, the schemas and the resolved labels, so that every repository can
        run apply and audit with the tool of its vendored handbook release."""
        root = self.source if (self.source / "tools" / TOOL).is_file() else TOOL_ROOT
        files = {f"tools/{TOOL}": (root / "tools" / TOOL).read_bytes(),
                 "tools/oc_release.py": (common_part(root, "tools") / "oc_release.py").read_bytes()}
        for path in sorted((root / "schemas" / "v1").glob("*.schema.json")):
            files[f"schemas/v1/{path.name}"] = path.read_bytes()
        for path in sorted(common_part(root, "schemas").glob("*.schema.json")):
            files[f"schemas/common/v1/{path.name}"] = path.read_bytes()
        self.executable.add(f"tools/{TOOL}")
        for lang in dict.fromkeys([CANONICAL, self.text.lang]):
            labels = self.text if lang == self.text.lang else self.locale(Findings(), CANONICAL)
            lines = [f"# The labels of this handbook release in '{lang}', resolved by the build for {TOOL}."]
            lines += [f"{key} = {toml_string(value)}" for key, value in labels.resolved().items()]
            files[f"locales/{lang}.toml"] = "\n".join(lines) + "\n"
        return files

    def write(self, folder):
        """Writes the release into an empty folder, with manifest.json and SHA256SUMS."""
        for rel, content in self.render().items():
            path = folder / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8", newline="\n")
            path.chmod(0o755 if rel in self.executable else 0o644)
        oc_release.write_manifest(
            folder,
            self.release["name"],
            self.release["version"],
            standard={"name": STANDARD, "version": self.catalogue_version},
            executable=sorted(self.executable),
            extra={"language": self.profile["standard"]["language"]},
        )
        if not self.validate("manifest.schema.json", json.loads((folder / oc_release.MANIFEST).read_text(
                encoding="utf-8")), oc_release.MANIFEST):
            raise RuntimeError("the written manifest does not match manifest.schema.json")
        oc_release.write_sha256sums(folder)


class ReleaseHandbook:
    """A built handbook release in place of its profile: what the audit needs, read from manifest.json,
    rules.json and kit.json, so that a repository can audit itself with its vendored release."""

    def __init__(self, folder):
        self.dir = Path(folder).resolve()
        self.findings = Findings()
        self.schemas, self.registry = load_schemas(TOOL_ROOT)
        self.rules, self.deviations, self.components, self.retired = {}, {}, [], {}
        self.loaded = self._load(str(folder))

    def _load(self, where):
        f = self.findings
        hint = VENDOR_HINT.format(folder=where)
        problems = oc_release.verify(self.dir)
        for problem in problems:
            f.error(where, problem, hint)
        if problems:
            return False
        try:
            manifest = json.loads((self.dir / oc_release.MANIFEST).read_text(encoding="utf-8"))
            rules = json.loads((self.dir / "rules.json").read_text(encoding="utf-8"))
            kit = json.loads((self.dir / KIT_FILE).read_text(encoding="utf-8"))
            if not (self.validate("manifest.schema.json", manifest, f"{where}/{oc_release.MANIFEST}")
                    and self.validate("kit.schema.json", kit, f"{where}/{KIT_FILE}")):
                return False
            self.release = {"name": manifest["name"], "version": manifest["version"]}
            self.catalogue_version = rules["standard"]["version"]
            self.organisation, self.packs, self.language = rules["organisation"], rules["packs"], rules["language"]
            for entry in rules["rules"]:
                meta = {key: entry[key] for key in ("pack", "level", "applies_to", "revision", "status")}
                meta.update({"must_from": entry["must_from"]} if "must_from" in entry else {})
                rule = Rule(entry["id"], entry["origin"], None, meta, {}, None)
                rule.area = entry["area"]
                self.rules[rule.id] = rule
                for deviation in entry["deviations"]:
                    item = {k: v for k, v in deviation.items() if k not in ("type", "for_current_revision")}
                    self.deviations.setdefault(deviation["type"], []).append(item)
        except (OSError, ValueError, KeyError, TypeError) as error:
            f.error(where, f"is no handbook release: {type(error).__name__}: {error}",
                    "Pass the profile folder with handbook.toml, or a handbook release built by handbook.py build.")
            return False
        self.components = [Component(entry["origin"], None, entry) for entry in kit["components"]]
        self._handbook_dir = kit["handbook_dir"]
        self._parameters = rules.get("parameters", {})
        return True

    def parameter_table(self):
        return self._parameters

    def validate(self, name, data, where):
        return validate(self.schemas, self.registry, name, data, where, self.findings)

    def locale(self, findings):
        folders = [folder for folder in (self.dir / "locales", TOOL_ROOT / "locales")
                   if (folder / f"{CANONICAL}.toml").is_file()]
        return Locale(folders, self.language, findings)

    def in_handbook(self, rule):
        return True  # a release holds only the rules of its handbook

    def handbook_rules(self):
        return list(self.rules.values())

    def kit_components(self):
        return self.components

    def targets(self, component):
        return [(target["source"], safe_path(target["path"])) for target in component.meta["targets"]]

    def handbook_dir(self):
        return self._handbook_dir

    def explanations_for(self, rule_id):
        return [e for e in self.deviations.get("explanation", []) if e["rule"] == rule_id]


def order_matches(spec):
    """Whether the order of a parameter, if it declares one, lists each of its enum values once."""
    if "order" not in spec:
        return True
    order, allowed = spec["order"], spec.get("enum")
    return allowed is not None and len(order) == len(allowed) and all(value in order for value in allowed)


def version_tuple(version):
    match = VERSION.match(version)
    return tuple(int(match[i]) for i in (1, 2, 3)) if match else None


def changelog_section(text, version):
    """The text of the section ## [version] of a changelog, or None."""
    heading = re.compile(rf"^##\s+\[?{re.escape(version)}\]?(\s|$)", re.M)
    start = heading.search(text)
    if not start:
        return None
    end = re.compile(r"^##\s", re.M).search(text, start.end())
    return text[start.end(): end.start() if end else len(text)]


def compare_releases(hb, previous):
    """Reports what changed since a previous release of the handbook: rules, areas and kit components
    that are gone without a major version, new rules, and a major version without migration notes."""
    f, folder = hb.findings, Path(previous)
    try:
        manifest = json.loads((folder / oc_release.MANIFEST).read_text(encoding="utf-8"))
        old_rules = {entry["id"]: entry for entry in
                     json.loads((folder / "rules.json").read_text(encoding="utf-8"))["rules"]}
        old_components = {entry["id"] for entry in
                          json.loads((folder / KIT_FILE).read_text(encoding="utf-8"))["components"]}
        old_version = manifest["version"]
    except (OSError, ValueError, KeyError, TypeError):
        raise UsageError(f"--since {previous} holds no handbook release",
                         "Pass the dist/ folder of the previous release, with manifest.json, rules.json and "
                         "kit.json, for example a checkout of its tag.") from None
    if manifest.get("name") != hb.release["name"]:
        f.warning(str(previous), f"is the release {manifest.get('name')}, not {hb.release['name']}",
                  "Pass the previous release of this handbook with --since.")
    new, old = version_tuple(hb.version), version_tuple(old_version)
    if old is None:
        raise UsageError(f"--since {previous}: its version {old_version} is not X.Y.Z",
                         "Pass the dist/ folder of a release built by handbook.py build.")
    if new <= old:
        f.warning("VERSION", f"{hb.version} is not later than the previous release {old_version}",
                  f"Raise VERSION above {old_version} by the rules of {spec_doc('releases.md', 'versioning')} "
                  "before building the next release.")
    major = new[0] > old[0] or (old[0] == 0 and new[:2] > old[:2])  # in 0.x a minor version may break
    next_major = f"{old[0] + 1}.0.0" if old[0] else f"0.{old[1] + 1}.0"
    rules = {rule.id: rule for rule in hb.handbook_rules()}
    gone = [("rule", rule_id) for rule_id in sorted(set(old_rules) - set(rules))]
    gone += [("area", area) for area in sorted({e["area"] for e in old_rules.values()} - set(hb.area_keys(rules.values())))]
    gone += [("kit component", cid) for cid in sorted(old_components - {c.id for c in hb.kit_components()})]
    for kind, name in gone:
        retired = f" (retired: {hb.retired[name]})" if kind == "rule" and name in hb.retired else ""
        if major:
            f.note("VERSION", f"{kind} {name} of {old_version} is gone{retired}")
        else:
            f.error("VERSION", f"{kind} {name} of {old_version} is gone{retired}: removed or renumbered without "
                    "a major version",
                    f"Raise VERSION to {next_major} and describe the migration under '### Migration' in "
                    f"CHANGELOG.md, or keep {name} and deprecate it first.")
    for rule_id in sorted(set(rules) - set(old_rules), key=lambda i: hb.sort_key(rules[i])):
        f.note("rules", f"new rule {rule_id} ({rules[rule_id].level}) since {old_version}: "
               f"{hb.localised(rules[rule_id])[1]}")
    if new[0] > old[0]:
        try:
            section = changelog_section((hb.dir / "CHANGELOG.md").read_text(encoding="utf-8"), hb.version)
        except OSError:
            section = None  # reported by check
        if section is not None and not re.search(r"^###\s+Migration\b", section, re.M):
            f.error("CHANGELOG.md", f"the major version {hb.version} has no section '### Migration'",
                    f"Add '### Migration' to the section of {hb.version} in CHANGELOG.md: what organisations "
                    "and repositories change when they update.")


def compare_ids(hb, listing):
    """Reports what became of the IDs of an organisation's own handbook before it moved onto the bases:
    each old ID is kept (as itself or as X-<old ID>), mapped to new IDs, or retired; the first release
    is a major version with migration notes for the repositories."""
    f, where = hb.findings, str(listing)
    try:
        text = Path(listing).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise UsageError(f"--since {listing} cannot be read: {error}",
                         "Pass the dist/ folder of the previous release, or a text file with one old ID per line.") from None
    rules = {rule.id: rule for rule in hb.handbook_rules()}
    seen, covered, counts = {}, set(), {"kept": 0, "mapped": 0, "retired": 0}
    major, minor, patch = version_tuple(hb.version)
    if major == 0 or minor or patch:
        f.error("VERSION", f"{hb.version} is no major version; the first release on the bases is one for every "
                "repository", f"Raise VERSION to a major version above the old handbook's, such as "
                f"{max(major + (1 if minor or patch else 0), 1)}.0.0, and describe the migration under '### Migration'.")
    for number, line in enumerate(text.split("\n"), 1):
        tokens = [token for token in re.split(r"[\s,]+", line.split("#", 1)[0]) if token and token != "->"]
        if not tokens:
            continue
        old, new, at = tokens[0], tokens[1:], f"{where}:{number}"
        if old in seen:
            f.warning(at, f"{old} is listed twice (first on line {seen[old]})", f"Remove the second line of {old} from {where}.")
            continue
        seen[old] = number
        if new == ["retired"]:  # the old rule is given up on purpose; the changelog says why
            counts["retired"] += 1
            continue
        if new:
            missing = [rule_id for rule_id in new if rule_id not in rules]
            if missing:
                f.error(at, f"{old} is mapped to {', '.join(missing)}, which {'is' if len(missing) == 1 else 'are'} "
                        "not a rule of this handbook",
                        f"Correct the new IDs of {old} in {where}, or add the rules they name.")
            else:
                covered |= set(new)
                counts["mapped"] += 1
            continue
        kept = {rule_id for rule_id in (old, f"X-{old}") if rule_id in rules}  # X-DOC-7 beside DOC-7 too
        retired = next((rule_id for rule_id in (old, f"X-{old}") if rule_id in hb.retired), None)
        if kept:
            covered |= kept
            counts["kept"] += 1
            if old in kept and rules[old].origin == "catalogue":
                f.note(at, f"{old} counts as kept, because the catalogue has a rule {old}: "
                       f"\"{hb.localised(rules[old])[1]}\"; if the old rule was about something else, map it "
                       f"to its new IDs on this line")
        elif retired:
            counts["retired"] += 1
        else:
            f.error(at, f"the old ID {old} is neither a rule of the handbook (as {old} or X-{old}), nor mapped, nor "
                    "retired", f"Write the rule as X-{old}, map {old} to its new IDs on its line in {where} "
                    f"({old} X-…), write '{old} -> retired' when it is given up, or retire X-{old} in retired of "
                    "handbook.toml with a reason.")
    f.note(where, f"{len(seen)} old ID(s): {counts['kept']} kept, {counts['mapped']} mapped, {counts['retired']} "
           "retired")
    for rule_id in sorted(set(rules) - covered, key=lambda i: hb.sort_key(rules[i])):
        f.note("rules", f"new rule {rule_id} ({rules[rule_id].level}) since the own handbook: "
               f"{hb.localised(rules[rule_id])[1]}")
    try:
        section = changelog_section((hb.dir / "CHANGELOG.md").read_text(encoding="utf-8"), hb.version)
    except OSError:
        section = None  # reported by check
    if section is not None and not re.search(r"^###\s+Migration\b", section, re.M):
        f.error("CHANGELOG.md", f"the first release on the bases, {hb.version}, has no section '### Migration'",
                f"Add '### Migration' to the section of {hb.version} in CHANGELOG.md: the old and new IDs, and what "
                "every repository changes when it moves to the new release.")


# Auditing


def in_scope(scope, name):
    return scope == "*" or any(fnmatch.fnmatchcase(name, pattern) for pattern in scope)


EXPIRY_NOTICE_DAYS = 30  # an exception that expires within this many days gets a warning


def advice(hb):
    """The level of a finding that only advises: a warning, or an error under audit --strict, which restores
    the errors of the audit before it became advisory; findings that were always warnings stay so. The audit
    fails by default only where a MUST rule is left unmet (also by a check), a vendored release does
    not verify, or a repository sets a parameter looser than the handbook's without a deviation."""
    return "error" if getattr(hb, "strict", False) else "warning"


def audit(hb, repos, today, checks=True, network=False, strict=False, complete=False):
    """Adds the audit findings to hb.findings and returns the conformance report as a dict; checks
    False skips every check (audit --no-checks), network True also runs the checks that need the
    network (audit --network), strict True makes every advice an error (audit --strict), and complete
    True says that repos are all of the organisation's (audit --all)."""
    hb.strict, hb.complete = strict, complete
    with tempfile.TemporaryDirectory() as tmp:
        # The auditor's own release: the checks run from it, and a vendored release that claims its name
        # and version is compared with it.
        folder, reason = own_release(hb, tmp, repos) if repos else (None, "--no-checks")
        hb.own_release = folder
        return audit_with(hb, repos, today, (folder, reason if checks else "--no-checks", network))


def names_of(repo, hb):
    """The name a repository's declaration gives it, else that of an invalid declaration, else its folder."""
    declaration = read_declaration(repo, hb.schemas, hb.registry, Findings(), "")
    return (declaration or raw_declaration(repo) or {}).get("name") or repo.name


def audit_with(hb, repos, today, checks):
    f = hb.findings
    exceptions, explanations = [], []
    audited = [names_of(Path(repo_dir).resolve(), hb) for repo_dir in repos]
    if isinstance(hb, ReleaseHandbook):
        # A repository that audits itself answers only for the exceptions that cover it.
        hb.deviations["exception"] = [e for e in hb.deviations.get("exception", [])
                                      if any(in_scope(e["scope"], name) for name in audited)]
    for kind in ("exception", "explanation"):
        for index, entry in enumerate(hb.deviations.get(kind, [])):
            rule, where = hb.rules.get(entry["rule"]), f"exceptions.toml: {kind} {entry['rule']}"
            revision = entry.get("revision")
            if rule and revision is not None and revision < rule.revision:  # still counts, asks for a review
                f.items = [item for item in f.items if item.code != f"review:{kind}:{index}"]
                say(f, "warning", where, "deviation_review", granted=revision, current=rule.revision, rule=rule.id,
                    kind=kind)
            if kind == "explanation":
                explanations.append(dict(entry))
                continue
            status = "valid"
            expires, granted = entry.get("expires"), entry.get("granted")
            if expires is not None and as_date(expires) < today:
                status = "expired"  # the MUST rule is unmet again where the exception covered it
                covers = getattr(hb, "complete", False) or any(in_scope(entry["scope"], name) for name in audited)
                say(f, "error" if covers else "warning", where, "exception_expired", date=expires, rule=entry["rule"])
            elif granted is not None and as_date(granted) > today:
                status = "not yet granted"
                say(f, "warning", where, "exception_not_yet", date=granted)
            elif expires is not None and (as_date(expires) - today).days <= EXPIRY_NOTICE_DAYS:
                say(f, "warning", where, "exception_expires_soon", date=expires, days=(as_date(expires) - today).days,
                    rule=entry["rule"])
            exceptions.append({**entry, "status": status})

    report_repos = []
    for repo_dir, claimed in zip(repos, audited):
        repo = Path(repo_dir).resolve()
        before = len(f.items)
        declaration = read_declaration(repo, hb.schemas, hb.registry, f, repo.name)
        raw = None if declaration else raw_declaration(repo)
        # An invalid declaration is advice and the audit goes on with what it still says; one that does
        # not parse hides its parameters, so it stays an error.
        if advice(hb) != "error" and (raw is not None or not (repo / REPOSITORY_FILE).exists()):
            f.items[before:] = [item._replace(level="warning") if item.level == "error" else item
                                for item in f.items[before:]]
        if audited.count(claimed) > 1:  # an exception's scope could match the wrong one
            say(f, "error", f"{repo.name}/{REPOSITORY_FILE}", "name_twice", name=claimed, repository=repo.name)
        elif (declaration or raw or {}).get("name") and claimed != repository_name(repo)[0]:
            found, origin = repository_name(repo)  # a folder name alone is a weak witness: then a note
            say(f, "warning" if origin == "the Git remote origin" else "note", f"{repo.name}/{REPOSITORY_FILE}",
                "name_differs", name=claimed, found=found,
                origin=origin, repository=repo.name)
        name = (declaration or raw or {}).get("name") or repo.name
        report_repos.append(audit_repository(hb, repo, name, declaration, exceptions, explanations, checks, raw))

    if repos and not isinstance(hb, ReleaseHandbook):  # a repository that audits itself sees only its own
        names = [entry["name"] for entry in report_repos]
        for kind, items in (("exception", exceptions), ("explanation", explanations)):
            for entry in items:
                if not any(in_scope(entry["scope"], name) for name in names):  # stale only if all are audited
                    say(f, "warning" if getattr(hb, "complete", False) else "note",
                        f"exceptions.toml: {kind} {entry['rule']}", "unmatched")

    components = [
        {"id": c.id, "kind": c.meta["kind"], "delivery": c.delivery, "licence": c.meta.get("licence"),
         "implements": c.meta.get("implements", []), "replaces": c.meta.get("replaces")}
        for c in hb.kit_components()
    ]
    return {
        "organisation": hb.organisation,
        "release": {"name": hb.release["name"], "version": hb.release["version"]},
        "standard": {"name": STANDARD, "version": hb.catalogue_version},
        "packs": hb.packs,
        "date": today.isoformat(),
        "exceptions": exceptions,
        "explanations": explanations,
        "components": components,
        "repositories": report_repos,
        "findings": f.as_json(levels=("error", "warning")),
        "summary": {"errors": f.count("error"), "warnings": f.count("warning")},
    }


def read_declaration(repo, schemas, registry, findings, where, missing=None):
    """repository.toml of a repository if it is valid; reports a missing or invalid one.

    A missing declaration is a warning in the audit, which falls back to the folder name; missing
    is the error message for commands that cannot do without it.
    """
    path = repo / REPOSITORY_FILE
    hint = (f"Write {REPOSITORY_FILE} with name, kind and visibility at the root of {where} "
            "(handbook.py init-repository does).")
    if not path.is_file():
        if missing:
            findings.error(where, missing, hint)
        else:
            say(findings, "warning", where, "no_declaration", repository=where)
        return None
    data = read_toml(path, findings, f"{where}/{REPOSITORY_FILE}")
    if data is None or not validate(schemas, registry, "repository.schema.json", data,
                                    f"{where}/{REPOSITORY_FILE}", findings):
        return None
    return data


def target_problem(repo, path, base):
    """Why a kit target may not be written into the repository, judged on resolved paths, or None."""
    if path is None:
        return "leaves the repository"
    folder = (repo / path).parent.resolve()
    if not folder.is_relative_to(repo):
        return "its folder resolves to a place outside the repository"
    if reserved_target(path, base) or any(
        inside(folder / posixpath.basename(path), (repo / reserved).resolve()) for reserved in (".git", base)
    ):
        return f"lies in .git/ or in the handbook folder {base}"
    return None


def link_state(dest, vendored):
    """How dest relates to a relative link to vendored: ok, missing, broken, not a link or other link."""
    if dest.is_symlink():
        if os.path.isabs(os.readlink(dest)) or os.path.realpath(dest) != os.path.realpath(vendored):
            return "other link"
        return "ok" if vendored.is_file() else "broken"
    return "not a link" if dest.exists() else "missing"


def licences_problem(repo):
    """Why licence texts may not be written into the repository's LICENSES/, or None."""
    folder = repo / "LICENSES"
    if folder.is_symlink() and not folder.resolve().is_relative_to(repo):
        return "resolves to a place outside the repository"
    if folder.exists() and not folder.is_dir():
        return "is not a folder"
    return None


def link_as_text(dest, link):
    """Whether dest is a small file that holds only the text of the link: a symbolic link that Git
    checked out as a file (core.symlinks=false, as on Windows without Developer Mode)."""
    try:
        return (dest.is_file() and not dest.is_symlink() and dest.stat().st_size < 4096
                and dest.read_text(encoding="utf-8").strip().replace("\\", "/") == link.replace("\\", "/"))
    except (OSError, UnicodeDecodeError):
        return False


SYMLINK_HINT = ("Turn on symbolic links and check {path} out again (on Windows: Developer Mode and git config "
                "core.symlinks true, or work in WSL), or add {cid} to kit.deselect in {declaration} and keep a "
                "file of your own.")


def vendored_releases(repo, base):
    """The vendored releases of a repository, the handbook's first: base, and every folder with a
    manifest.json next to it and in external/ (such as the brand's), inside the repository."""
    found = [repo / base]
    for parent in dict.fromkeys([posixpath.dirname(posixpath.normpath(base)), "external"]):
        folder = repo / parent
        if not parent or not folder.is_dir() or not folder.resolve().is_relative_to(repo):
            continue
        for child in sorted(folder.iterdir()):
            if (child.is_dir() and (child / oc_release.MANIFEST).is_file()
                    and child.resolve() != (repo / base).resolve() and child.resolve().is_relative_to(repo)):
                found.append(child)
    return found


def missing_licences(repo, releases):
    """Licence texts of the vendored releases that the repository's LICENSES/ lacks (REUSE reads only there):
    [(text, release)], each name once.

    Anything at the path, also a link, counts as present and is never replaced.
    """
    found = {}
    for release in releases:
        for path in sorted((release / "LICENSES").glob("*.txt")):
            target = repo / "LICENSES" / path.name
            if not (target.exists() or target.is_symlink()):
                found.setdefault(path.name, (path, release))
    return [found[name] for name in sorted(found)]


TOOL_FOLDERS = {".git", "node_modules", ".venv", "venv", ".direnv", ".claude", ".tox", ".nox", "__pycache__",
                ".cache", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".ds-tools"}  # without Git: not own files


def git_files(repo):
    """The files of a Git working tree below repo that are tracked or untracked and not ignored
    (.gitignore), relative to it, or None without Git. The repository's own configuration runs no
    program: core.fsmonitor is turned off and no pager starts."""
    environment = {key: os.environ[key] for key in (*CHECK_ENVIRONMENT, "PATH") if key in os.environ}
    environment.update(GIT_PAGER="cat", GIT_TERMINAL_PROMPT="0")
    try:
        done = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", str(repo), "ls-files", "-z", "-c", "-o",
                               "--exclude-standard"], capture_output=True, timeout=GIT_SECONDS,
                              stdin=subprocess.DEVNULL, env=environment)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if done.returncode != 0:
        return None
    return sorted({name for name in done.stdout.decode("utf-8", "replace").split("\0") if name})


def repository_files(repo, skip=()):
    """The repository's own files: with Git those that git ls-files lists (tracked, or untracked and not
    ignored), without Git those outside the folders of TOOL_FOLDERS; never files in a LICENSES/ folder,
    symbolic links, or files in the folders of skip (the resolved vendored releases)."""
    repo, skip = Path(repo).resolve(), [Path(folder) for folder in skip]
    listed = git_files(repo)
    if listed is None:
        listed = []
        for root, folders, files in os.walk(repo):
            here = Path(root)
            folders[:] = sorted(d for d in folders if d not in TOOL_FOLDERS and not (here / d).is_symlink())
            listed += [(here / name).relative_to(repo).as_posix() for name in sorted(files)]
    found = []
    for rel in listed:
        parts = rel.split("/")
        path = repo / rel
        if "LICENSES" in parts[:-1] or ".git" in parts or path.is_symlink() or not path.is_file():
            continue
        resolved = path.resolve()
        if resolved.is_relative_to(repo) and not any(resolved.is_relative_to(folder) for folder in skip):
            found.append(path)
    return found


def licence_ids(repo, skip):
    """SPDX identifiers the repository names: in its REUSE.toml files, .license files and file headers of
    its own files (repository_files), outside the folders in skip (the vendored releases)."""
    # REUSE-IgnoreStart
    found, header = set(), re.compile(r"SPDX-License-Identifier\s*[:=]\s*\"?([^\"\n]+)")
    # REUSE-IgnoreEnd
    for path in repository_files(repo, skip):
        name = path.name
        try:
            with open(path, "rb") as handle:
                head = handle.read(None if name == "REUSE.toml" or name.endswith(".license") else 4096)
        except OSError:
            continue
        for match in header.finditer(head.decode("utf-8", "replace")):
            found.update(re.findall(r"[A-Za-z0-9.+-]+", match[1].replace(" AND ", " ").replace(" OR ", " ")))
    return found


def reuse_annotation_glob(pattern):
    """A REUSE.toml path pattern as a regular expression: ** matches across folders, * within one."""
    parts = re.split(r"(\*\*|\*)", pattern)
    return re.compile("".join(".*" if p == "**" else "[^/]*" if p == "*" else re.escape(p) for p in parts) + "$")


def source_licences(repo, releases):
    """Licence texts of the repository's own sources that its LICENSES/ lacks: for every licence that the
    repository names (REUSE.toml, .license files, headers) and no vendored release ships, a file
    <licence>.txt elsewhere in the repository, such as the licence of the fonts in src/fonts/OFL-1.1.txt
    of a brand. [(text, None)], the first in path order for each name."""
    skip = {release.resolve() for release in releases}
    shipped = {path.name for release in releases for path in (release / "LICENSES").glob("*.txt")}
    wanted = {f"{licence}.txt" for licence in licence_ids(repo, skip)} - shipped
    wanted = {name for name in wanted if not ((repo / "LICENSES" / name).exists()
                                              or (repo / "LICENSES" / name).is_symlink())}
    found = {}
    if not wanted:
        return []
    for path in repository_files(repo, skip):
        if path.name in wanted:
            found.setdefault(path.name, path)
    return [(found[name], None) for name in sorted(found)]


def local_vendir_sources(repo):
    """The folders that vendir.yml of the repository fills from a directory: source, a folder of this
    machine, read line by line (the tool needs no YAML library). A folder is the path of a directory
    entry joined with the path of its content, so both `external` + `handbook` and `external/handbook`
    + `.` give external/handbook."""
    try:
        lines = (repo / "vendir.yml").read_text(encoding="utf-8").split("\n")
    except (OSError, UnicodeDecodeError):
        return []
    entry = re.compile(r"^(\s*)- path:\s*[\"']?([^\"'#]+?)[\"']?\s*(#.*)?$")
    directory, folder, found = None, None, []
    for line in lines:
        match = entry.match(line)
        if match:
            depth, path = len(match[1]), match[2].strip()
            if directory is None or depth <= directory[0]:
                directory, folder = (depth, path), None
            else:
                folder = posixpath.normpath(posixpath.join(directory[1], path))
            continue
        if folder and re.match(r"^\s*directory:\s*$", line) and folder not in found:
            found.append(folder)
    return found


def audit_licences(f, repo, name, base):
    """Licence texts and root REUSE.toml of a repository with a vendored release (releases.md of common)."""
    releases = vendored_releases(repo, base)
    for text, release in missing_licences(repo, releases) + source_licences(repo, releases):
        folder = (release or text.parent).relative_to(repo).as_posix()
        say(f, "warning", f"{name}/LICENSES/{text.name}", "licence_missing" if release else "licence_in_sources",
            folder=f"{folder}/LICENSES" if release else folder, repository=name)
    for release in releases:  # a text that an earlier release shipped and the repository kept
        for path in sorted((release / "LICENSES").glob("*.txt")):
            target = repo / "LICENSES" / path.name
            try:
                differs = target.is_file() and not target.is_symlink() and target.read_bytes() != path.read_bytes()
            except OSError:
                differs = False
            if differs:
                say(f, "warning", f"{name}/LICENSES/{path.name}", "licence_differs",
                    release=f"{release.relative_to(repo).as_posix()}/LICENSES/{path.name}", repository=name)
    shipped = {path.stem for release in releases for path in (release / "LICENSES").glob("*.txt")}
    present = sorted(path for path in (repo / "LICENSES").glob("*.txt") if path.stem not in shipped)
    if present:
        used = licence_ids(repo, {release.resolve() for release in releases})
        for path in present:
            if path.stem not in used:
                say(f, "warning", f"{name}/LICENSES/{path.name}", "licence_unused", file=f"{name}/LICENSES/{path.name}")
    try:
        reuse = tomllib.loads((repo / "REUSE.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return
    probe = f"{posixpath.normpath(base)}/{oc_release.MANIFEST}"
    for annotation in reuse.get("annotations", []):
        precedence = annotation.get("precedence", "closest")
        paths = annotation.get("path", [])
        paths = [paths] if isinstance(paths, str) else paths
        if precedence in ("aggregate", "override") and any(
                isinstance(p, str) and reuse_annotation_glob(p).match(probe) for p in paths):
            say(f, "warning", f"{name}/REUSE.toml", "reuse_precedence", precedence=precedence, base=base,
                repository=name)


def raw_declaration(repo):
    """What an invalid repository.toml still says that the audit must not ignore: its name, its
    parameters and its explanations, as far as they have the right form, or None. A looser parameter
    thus counts even beside an unknown key."""
    try:
        data = tomllib.loads((repo / REPOSITORY_FILE).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return None
    raw = {}
    if isinstance(data.get("name"), str) and REPOSITORY_NAME.match(data["name"]):
        raw["name"] = data["name"]
    if isinstance(data.get("params"), dict):
        raw["params"] = plain(data["params"])
    items = data.get("explanation")
    raw["explanation"] = [
        {key: value for key, value in item.items()
         if key in ("rule", "reason") or (key == "revision" and isinstance(value, int) and not isinstance(value, bool))}
        for item in (items if isinstance(items, list) else [])
        if isinstance(item, dict) and isinstance(item.get("rule"), str) and isinstance(item.get("reason"), str)]
    for item, source in zip(raw["explanation"], [i for i in (items if isinstance(items, list) else [])
                                                 if isinstance(i, dict) and isinstance(i.get("rule"), str)
                                                 and isinstance(i.get("reason"), str)]):
        if isinstance(source.get("checks"), list) and all(isinstance(c, str) for c in source["checks"]):
            item["checks"] = source["checks"]
    return raw


def audit_repository(hb, repo, name, declaration, exceptions, explanations, checks, raw=None):
    f = hb.findings
    outside = [rule.id for rule in hb.handbook_rules() if not applies(rule.meta["applies_to"], declaration)]
    result = {
        "name": name,
        "kind": declaration["kind"] if declaration else None,
        "visibility": declaration["visibility"] if declaration else None,
        "handbook": None,
        "rules_not_applying": outside,
        "deviations": [],
        "explanations": [e["rule"] for e in explanations if in_scope(e["scope"], name) and e["rule"] not in outside],
        "exceptions": [e["rule"] for e in exceptions
                       if in_scope(e["scope"], name) and e["rule"] not in outside and e["status"] == "valid"],
        "params": [],
        "kit": [],
        "checks": [],
    }
    if not (repo / "AGENTS.md").is_file():
        say(f, "warning", name, "no_agents", repository=name)
    items = (declaration or raw or {}).get("explanation", [])
    for item in items:
        rule_id, reason = item["rule"], item["reason"]
        where = f"{name}/{REPOSITORY_FILE}: explanation {rule_id}"
        rule = hb.rules.get(rule_id)
        entry = {"rule": rule_id, "level": rule.level if rule else None, "reason": reason,
                 **({"checks": item["checks"]} if item.get("checks") else {})}
        values = {"rule": rule_id, "repository": name}
        if rule is None or not hb.in_handbook(rule):
            say(f, advice(hb), where, "unknown_rule", **values)
            entry["status"] = "unknown rule"
        elif rule_id in outside:
            say(f, "warning", where, "rule_does_not_apply", kinds=", ".join(declaration["kind"]),
                visibility=declaration["visibility"], **values)
            entry["status"] = "does not apply"
        elif rule.level == "MUST":
            covering = [
                e for e in exceptions
                if e["rule"] == rule_id and in_scope(e["scope"], name) and e["status"] == "valid"
            ]
            if covering:  # the organisation's exception is the record; repository.toml need not repeat it
                until = covering[0].get("expires")
                entry["status"] = f"exception until {until}" if until else "exception"
                say(f, "warning", where, "must_explained_twice", **values)
            else:
                say(f, "error", where, "must_without_exception", **values)
                entry["status"] = "no valid exception"
        elif rule.level == "MAY":
            say(f, "warning", where, "may_rule", **values)
            entry["status"] = "not needed"
        else:
            entry["status"] = "explained"
            if "must_from" in rule.meta:
                say(f, "warning", where, "becomes_must", version=rule.meta["must_from"], **values)
        if rule is not None and "revision" in item:
            entry["revision"] = item["revision"]
            if item["revision"] > rule.revision:
                say(f, advice(hb), where, "explanation_revision_unknown", revision=item["revision"],
                    current=rule.revision, **values)
            elif item["revision"] < rule.revision:
                say(f, "warning", where, "explanation_outdated", revision=item["revision"], current=rule.revision,
                    **values)
        if not reason.strip():
            say(f, advice(hb), where, "reason_empty", **values)
            entry["status"] = "reason empty"
        result["deviations"].append(entry)

    # Deviations that count: the explanations of repository.toml that explain a SHOULD rule or are covered by
    # a valid exception, the organisation's explanations and its valid exceptions for this repository; an
    # expired exception or an empty reason does not let check findings or a looser parameter pass.
    deviating = ({entry["rule"] for entry in result["deviations"]
                  if entry["status"] == "explained" or entry["status"].startswith("exception")}
                 | set(result["explanations"])
                 | {e["rule"] for e in exceptions if in_scope(e["scope"], name) and e["status"] == "valid"})
    audit_params(hb, name, declaration or raw, deviating, set(outside), result)
    # Which findings of checks no longer count: about a rule an exception covers or that does not apply,
    # of any check; about an explained rule, only of the checks the explanation names in checks.
    silenced = {rule: None for rule in set(outside) | {e["rule"] for e in exceptions
                                                        if in_scope(e["scope"], name) and e["status"] == "valid"}}
    explained = set()
    named = [(entry["rule"], entry.get("checks", [])) for entry in result["deviations"] if entry["status"] == "explained"]
    named += [(e["rule"], e.get("checks", [])) for e in explanations
              if in_scope(e["scope"], name) and e["rule"] not in outside]
    for rule, ids in named:
        explained.add(rule)
        if silenced.get(rule, ()) is not None:
            silenced[rule] = set(silenced.get(rule) or ()) | set(ids)
    audit_explained_checks(hb, name, items, explanations)
    # The checks of the auditor's own release, whatever the repository vendors.
    run_checks(hb, checks, repo, name, declaration, result, silenced, set(outside), explained)
    base = hb.handbook_dir()
    if declaration and declaration.get("handbook_dir", base) != base:  # optional: the handbook's by default
        declared = declaration["handbook_dir"]
        say(f, advice(hb), f"{name}/{REPOSITORY_FILE}", "handbook_dir", declared=declared, base=base,
            repository=name)
        base = declared
    explained = "AGT-3" in {item["rule"] for item in items} or "AGT-3" in result["explanations"] or "AGT-3" in outside
    if handbook_folder_problem(repo, base):
        say(f, "error", f"{name}/{base}", "release_link", problem=handbook_folder_problem(repo, base),
            folder=f"{name}/{base}")
        return result
    manifest = repo / base / oc_release.MANIFEST
    if not manifest.is_file():
        folder = repo / base
        if folder.is_dir() and any(folder.iterdir()):  # files without a manifest: a release that cannot verify
            say(f, "error", f"{name}/{base}", "release_without_manifest", folder=f"{name}/{base}")
        elif not explained:
            say(f, advice(hb), name, "no_release", base=base, repository=name)
        return result
    problems = oc_release.verify(repo / base)
    for problem in problems:
        say(f, "error", f"{name}/{base}", "release_problem", problem=problem, folder=f"{name}/{base}")
    audit_kit(hb, repo, name, declaration, base, result)
    audit_licences(f, repo, name, base)
    for folder in local_vendir_sources(repo):
        say(f, "note", f"{name}/vendir.yml", "local_source", base=folder.rstrip("/") + "/", repository=name)
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return result
    if not hb.validate("manifest.schema.json", data, f"{name}/{base}{oc_release.MANIFEST}"):
        return result
    result["handbook"] = {"name": data.get("name"), "version": data.get("version"), "verified": not problems}
    if data.get("name") != hb.release["name"]:
        say(f, "error", name, "foreign_release", pinned=data.get("name"), release=hb.release["name"],
            repository=name, base=base)
    elif data.get("version") != hb.release["version"]:
        say(f, "warning", name, "other_version", pinned=data.get("version"), version=hb.release["version"],
            repository=name)
    else:
        differing = differs_from_own(hb, data)
        if differing:
            say(f, "error", f"{name}/{base}", "release_differs", paths=", ".join(differing[:5])
                + (", …" if len(differing) > 5 else ""), folder=f"{name}/{base}", version=hb.release["version"])
    return result


def handbook_folder_problem(repo, base):
    """Why the folder of the vendored handbook cannot hold the repository's own copy: it, or a folder on
    its way, is a symbolic link, or it resolves outside the repository; else None."""
    folder, here = repo / base.rstrip("/"), repo
    for part in Path(base.rstrip("/")).parts:
        here = here / part
        if here.is_symlink():
            return f"{here.relative_to(repo).as_posix()} is a symbolic link"
    if folder.exists() and not folder.resolve().is_relative_to(repo.resolve()):
        return "it resolves to a place outside the repository"
    return None


def differs_from_own(hb, manifest):
    """The files in which a vendored release differs from the auditor's own release of the same name and
    version, by the hashes of their manifests; [] when they agree or no own release lies outside."""
    own = getattr(hb, "own_release", None)
    try:
        theirs = json.loads((own / oc_release.MANIFEST).read_text(encoding="utf-8"))["files"] if own else None
    except (OSError, ValueError, KeyError, TypeError):
        return []
    if not isinstance(theirs, dict) or not isinstance(manifest.get("files"), dict):
        return []
    mine = manifest["files"]
    return sorted(path for path in set(mine) | set(theirs)
                  if (mine.get(path) or {}).get("sha256") != (theirs.get(path) or {}).get("sha256"))


def audit_explained_checks(hb, name, items, explanations):
    """checks of an explanation in repository.toml names checks of the handbook that implement its rule."""
    known = {component.id: component.meta for component in hb.kit_components()}
    for item in items:
        for cid in item.get("checks", []):
            meta = known.get(cid, {})
            if meta.get("kind") != "check" or item["rule"] not in meta.get("implements", []):
                say(hb.findings, advice(hb), f"{name}/{REPOSITORY_FILE}: explanation {item['rule']}",
                    "explanation_check_unknown", check=cid, rule=item["rule"], repository=name)


def audit_params(hb, name, declaration, deviating, outside, result):
    """The parameters a repository sets in its declaration (decision 0027 of the project): a value at
    least as strict as the handbook's, by the order its rules declare, needs no deviation; a looser or
    other value is a deviation from every rule that uses the parameter and applies to the repository."""
    f, table, where = hb.findings, hb.parameter_table(), f"{name}/{REPOSITORY_FILE}"
    for param, value in sorted((declaration or {}).get("params", {}).items()):
        spec = table.get(param)
        values = {"param": param, "value": value, "repository": name}
        entry = {"name": param, "value": value, "handbook": spec["value"] if spec else None}
        result["params"].append(entry)
        if spec is None:
            say(f, advice(hb), where, "param_unknown", **values)
            entry["status"] = "unknown"
            continue
        values["handbook"] = spec["value"]
        if "enum" in spec and value not in spec["enum"]:  # with an order, it cannot be judged at least as strict
            say(f, "error" if spec.get("order") else advice(hb), where, "param_not_allowed",
                allowed=", ".join(map(str, spec["enum"])), **values)
            entry["status"] = "not allowed"
            continue
        rules = [rule for rule in spec["rules"] if rule not in outside]
        order = spec.get("order")
        if value == spec["value"]:
            entry["status"] = "same"
            say(f, "note", where, "param_same", **values)
        elif order and order.index(value) > order.index(spec["value"]):
            entry["status"] = "stricter"
            say(f, "note", where, "param_stricter", **values)
        elif not rules:
            entry["status"] = "does not apply"
            say(f, "warning", where, "param_not_applying", **values)
        else:
            missing = [rule for rule in rules if rule not in deviating]
            entry["status"] = "deviation" if not missing else "no deviation recorded"
            if missing:
                say(f, "error" if order else advice(hb), where, "param_looser" if order else "param_other",
                    rules=", ".join(missing), **values)


def audit_kit(hb, repo, name, declaration, base, result):
    """Checks the links of the reference components that apply to the repository."""
    f = hb.findings
    deselected = set((declaration or {}).get("kit", {}).get("deselect", []))
    components = hb.kit_components()
    for cid in sorted(deselected - {c.id for c in components}):
        say(f, "warning", f"{name}/{REPOSITORY_FILE}", "deselect_unknown", component=cid, repository=name)
    for component in components:
        if component.id in deselected or not applies(component.meta["applies_to"], declaration):
            continue
        if component.delivery == "fetched":
            continue  # it stays in the release, for tools that fetch it from there
        if component.delivery != "reference":
            audit_scaffold(f, repo, name, component, hb.targets(component), base, result)
            continue
        for source, path in hb.targets(component):
            problem = target_problem(repo, path, base)
            values = {"component": component.id, "repository": name, "path": f"{name}/{path}",
                      "target": f"{base}{source}"}
            if path is None or problem:
                if path is not None:
                    say(f, advice(hb), f"{name}/{path}", "target_unsafe", problem=problem, **values)
                continue
            state = link_state(repo / path, repo / base / source)
            result["kit"].append({"component": component.id, "path": path, "status": state})
            where = f"{name}/{path}"
            if state == "missing":
                say(f, "warning", where, "link_missing", **values)
            elif state == "broken":
                say(f, advice(hb), where, "link_broken", base=base, **values)
            elif state == "not a link" and link_as_text(repo / path, os.path.relpath(
                    repo / base / source, (repo / path).parent.resolve())):
                say(f, "warning", where, "link_as_text", **values)
            elif state != "ok":
                say(f, "warning", where, "link_other", state=state, **values)
    audit_stale_links(f, repo, name, base, {path for c in components for _, path in hb.targets(c) if path})


CHECK_SECONDS = 60  # the time limit of one check
CHECK_OUTPUT = 1 << 20  # at most 1 MiB of each output stream of a check
CHECK_ENVIRONMENT = ("HOME", "TMPDIR", "TMP", "TEMP", "LANG", "LC_ALL", "LC_CTYPE", "SYSTEMROOT")
IN_A_REPOSITORY = "the release lies in an audited repository"


def own_release(hb, tmp, repos):
    """(release, reason): the auditor's own handbook release, from which alone checks run, or None and
    why no check runs. A release given to audit counts only if it lies outside every audited
    repository, whose files are input and never code; a profile is built into the temporary folder tmp."""
    if isinstance(hb, ReleaseHandbook):
        if any(hb.dir.is_relative_to(Path(repo).resolve()) for repo in repos):
            return None, IN_A_REPOSITORY
        return hb.dir, None
    saved, hb.findings = hb.findings, Findings()  # the build's notes are not findings of the audit
    try:
        folder = Path(tmp) / "release"
        folder.mkdir()
        hb.write(folder)
        return folder.resolve(), None
    except Exception as error:  # noqa: BLE001 - reported as one finding, the audit goes on
        say(saved, "error", "kit", "release_not_built", error=f"{type(error).__name__}: {error}")
        return None, "the handbook release could not be built"
    finally:
        hb.findings = saved


def check_components(hb, release):
    """The checks of the auditor's own release: the entries of its kit.json, or, when no check runs,
    the check components of the handbook."""
    if release is not None:
        try:
            kit = json.loads((release / KIT_FILE).read_text(encoding="utf-8"))
            return [c for c in kit["components"] if c.get("kind") == "check"]
        except (OSError, ValueError, KeyError, TypeError):
            return []
    return [{"id": c.id, "applies_to": c.meta["applies_to"], "implements": c.meta.get("implements", []),
             **({"network": True} if c.meta.get("network") else {})}
            for c in hb.kit_components() if c.meta["kind"] == "check"]


def run_checks(hb, checks, repo, name, declaration, result, silenced, outside=frozenset(), explained=frozenset()):
    """Runs the checks of the auditor's own release that apply to the repository (spec/kit.md) and
    adds their findings; checks is (release, reason why none runs, whether checks that need the network
    run). The repository only chooses which checks apply (its kinds, visibility and kit.deselect); it
    never provides code, and the options come from the handbook. A check also runs where the repository
    deviates from the rules it checks: only its findings about those rules become notes. Every check of
    the handbook appears in the report, a skipped one with its reason."""
    release, reason, network = checks
    deselected = set((declaration or {}).get("kit", {}).get("deselect", []))
    for component in check_components(hb, release if reason is None else None):
        implements = component.get("implements", [])
        why = ("deselected in repository.toml" if component["id"] in deselected else
               "does not apply to the repository" if not applies(component["applies_to"], declaration) else
               reason if reason is not None else
               "the rules it checks do not apply to the repository" if implements and set(implements) <= outside
               else "needs the network; audit --network runs it" if component.get("network") and not network
               else None)
        must = [rule for rule in implements if rule in hb.rules and hb.rules[rule].level == "MUST"
                and rule not in outside]
        if component["id"] in deselected and must:  # no deviation, but nothing checks the MUST rule then
            say(hb.findings, "warning", f"{name}/{REPOSITORY_FILE}", "check_deselected_must", check=component["id"],
                rules=", ".join(must), repository=name)
        if why:
            result["checks"].append({"component": component["id"], "status": "skipped", "reason": why})
        else:
            result["checks"].append(run_check(hb, release, repo, name, component, silenced, explained))


def search_path(repo):
    """PATH for a check: absolute, non-empty entries outside the audited repository, so that no
    command of the repository is found by name."""
    entries = [entry for entry in os.environ.get("PATH", "").split(os.pathsep)
               if entry and os.path.isabs(entry) and not Path(entry).resolve().is_relative_to(repo)]
    return os.pathsep.join(entries)


def end_group(process):
    """Ends the check and every process it started. On POSIX the check leads a session of its own,
    whose process group is killed; on Windows the standard library ends only the check itself, not
    processes it started (a documented limit)."""
    if os.name == "nt":
        if process.poll() is None:
            process.kill()
        return
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def run_check(hb, release, repo, name, component, silenced=None, explained=frozenset()):
    """Runs one check of the auditor's release on a repository, which is read-only input, and merges
    its findings; a check that fails to run or misbehaves becomes one error. A finding that names a rule
    the repository deviates from becomes a note, and an error becomes a warning unless the rule it is
    about is a MUST rule or the component says level = "error" (spec/kit.md). Returns the entry of the
    conformance report."""
    f = hb.findings
    cid, run = component["id"], component.get("run", "")
    path = (release / run).resolve() if safe_path(run) else None
    python = run.endswith(".py")
    values = {"check": cid, "repository": name, "run": f"{'python3 ' if python else ''}kit/{cid}/"
              f"{posixpath.basename(run)}"}
    entry = {"component": cid, "status": "could not run"}
    implements = component.get("implements", [])
    silenced = silenced or {}

    def quiet(rules):
        """Whether findings about rules no longer count for this check (spec/kit.md)."""
        return bool(rules) and all(rule in silenced and (silenced[rule] is None or cid in silenced[rule])
                                   for rule in rules)

    # A check that could not run counts like an error it would have reported: an error where it checks a
    # MUST rule (or says level = "error", also through [kit] strict), a note where the repository
    # explains every rule it checks, advice otherwise.
    unrun = ("note" if quiet(implements) else
             "error" if error_allowed(hb, component, implements) else advice(hb))

    def failed(key, stderr=b"", **more):
        tail = stderr.decode("utf-8", "replace").strip().splitlines()[-1:] if stderr else []
        say(f, unrun, name, key, detail=f": {tail[0][:200]}" if tail else "", **values, **more)
        return entry

    if path is None or not path.is_relative_to(release) or not path.is_file():
        return failed("check_not_a_file", file=run)
    # Isolated (-I): neither the repository, the folder of the check nor the user's modules come first;
    # -X utf8 because -I ignores PYTHONUTF8.
    isolated = [sys.executable, "-I", "-B", "-X", "utf8"]
    command = [*isolated, str(path)] if python else [str(path)]
    command += [str(repo), "--options", json.dumps(component.get("options", {}), sort_keys=True)]
    environment = {key: os.environ[key] for key in CHECK_ENVIRONMENT if key in os.environ}
    environment.update(PATH=search_path(repo), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    group = {"start_new_session": True}
    if os.name == "nt":  # the working directory is no place to look for commands
        environment["NoDefaultCurrentDirectoryInExePath"] = "1"
        group = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    if component.get("requirements"):
        missing = missing_requirements(isolated, component["requirements"], release, environment)
        if missing is None:
            return failed("check_requirements_unknown")
        if missing:
            return failed("check_requirements", missing=", ".join(missing))
    try:
        process = subprocess.Popen(command, cwd=repo, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, env=environment, **group)
    except OSError as error:
        return failed("check_cannot_start", error=error.strerror or str(error))
    streams = {"out": bytearray(), "err": bytearray()}
    too_long = threading.Event()

    def read(pipe, buffer):
        """Reads one stream while it is written and stops the check once it passes the limit."""
        for chunk in iter(lambda: pipe.read1(65536), b""):
            if len(buffer) + len(chunk) > CHECK_OUTPUT:
                buffer += chunk[:CHECK_OUTPUT - len(buffer)]
                too_long.set()
                end_group(process)
                break
            buffer += chunk
        pipe.close()

    readers = [threading.Thread(target=read, args=(pipe, streams[key]), daemon=True)
               for key, pipe in (("out", process.stdout), ("err", process.stderr))]
    for reader in readers:
        reader.start()
    try:
        code = process.wait(timeout=CHECK_SECONDS)
        timed_out = False
    except subprocess.TimeoutExpired:
        timed_out = True
    end_group(process)  # also what the check left running
    code = process.wait()
    for reader in readers:
        reader.join(timeout=5)
    stdout, stderr = bytes(streams["out"]), bytes(streams["err"])
    if timed_out:
        return failed("check_timeout", seconds=CHECK_SECONDS)
    if too_long.is_set():
        return failed("check_too_much", stderr, mib=CHECK_OUTPUT // (1 << 20))
    try:
        data = json.loads(stdout.decode("utf-8"))
        schemas, registry = load_schemas(TOOL_ROOT)
        valid = not list(Draft202012Validator(schemas["findings.schema.json"], registry=registry)
                         .iter_errors(data))
    except (UnicodeDecodeError, ValueError):
        valid = False
    if not valid:
        if code == 2:
            return failed("check_exit_2", stderr)
        return failed("check_invalid", stderr, code=code)
    wrong = [f"{key} is {data[key]!r}, not {want!r}" for key, want in
             (("tool", cid), ("command", "check"), ("target", str(repo))) if data[key] != want]
    wrong += [f"a finding names the rule {rule!r}, which it does not implement" for rule in
              sorted({item["rule"] for item in data["findings"] if "rule" in item} - set(implements))]
    if wrong:
        return failed("check_wrong", stderr, details="; ".join(wrong))
    errors = False
    for item in data["findings"]:
        inner, rule = item["where"].strip("/"), item.get("rule")
        where = f"{name}/{inner}" if inner not in ("", ".") else name
        level, about = item["level"], [rule] if rule else implements
        silent = quiet(about)  # an exception, a rule that does not apply, or an explanation naming this check
        if silent:
            level = "note"
        elif level == "error" and not error_allowed(hb, component, about):
            level = "warning"
        errors |= level == "error"
        key = ("check_finding_deviating" if silent else
               "check_finding_explained" if rule and rule in explained else
               "check_finding_rule" if rule else "check_finding")
        hint = item.get("hint")
        if hint or level != "error":
            f.add(level, where, english()(f"audit_{key}", message=item["message"], rule=rule, **values), hint,
                  label=(key, {"message": item["message"], "rule": rule, **values}))
        else:
            say(f, level, where, key, message=item["message"], rule=rule, **values)
    if code == 2:
        return failed("check_exit_2", stderr)
    if code not in (0, 1) or (code == 1) != (not data["ok"]):
        return failed("check_exit_mismatch", stderr, code=code, ok=str(data["ok"]).lower())
    entry["status"] = "failed" if errors else "passed"
    return entry


def error_allowed(hb, component, rules):
    """Whether a check may report an error about rules: when one of them is a MUST rule, or the component
    says level = "error" (also through [kit] strict); level = "warning" never allows one. The errors of a
    check that implements no rule are advice: warnings, errors only under audit --strict."""
    level = component.get("level")
    if level:
        return level == "error"
    if not rules:
        return advice(hb) == "error"
    return any(hb.rules[rule].level == "MUST" for rule in rules if rule in hb.rules)


REQUIREMENT = re.compile(r"^\s*(?P<name>[A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:>=\s*(?P<least>[0-9]+(?:\.[0-9]+)*))?\s*$")
# Runs in the interpreter of the checks, isolated like them: which requirements it lacks, as JSON.
REQUIREMENTS_PROBE = """import importlib.metadata as metadata, json, re, sys
def release(version):
    match = re.match(r"[0-9]+(?:[.][0-9]+)*", version)
    return [int(part) for part in match[0].split(".")] if match else []
missing = []
for name, least in json.loads(sys.argv[1]):
    try:
        have = metadata.version(name)
    except metadata.PackageNotFoundError:
        missing.append(name + (">=" + least if least else ""))
        continue
    if least and release(have) < release(least):
        missing.append(name + ">=" + least + " (" + have + " is installed)")
print(json.dumps(missing))
"""


def missing_requirements(isolated, requirements, release, environment):
    """The requirements of a Python check that the auditor's isolated interpreter lacks, or None if that
    cannot be found out. The probe is the auditor's own code and runs in its own release folder."""
    wanted = [[m["name"], m["least"]] for m in map(REQUIREMENT.match, requirements) if m]
    try:
        done = subprocess.run([*isolated, "-c", REQUIREMENTS_PROBE, json.dumps(wanted)], cwd=release,
                              stdin=subprocess.DEVNULL, capture_output=True, env=environment, timeout=CHECK_SECONDS)
        missing = json.loads(done.stdout.decode("utf-8")) if done.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None
    return missing if isinstance(missing, list) else None




def audit_scaffold(f, repo, name, component, targets, base, result):
    """Notes the scaffold copies of a component that differ from the original in the release."""
    for source, path in targets:
        if path is None or target_problem(repo, path, base):
            continue
        dest, original = repo / path, repo / base / source
        if not dest.is_file() or dest.is_symlink() or not original.is_file():
            continue
        changed = dest.read_bytes() != original.read_bytes()
        result["kit"].append({"component": component.id, "path": path,
                              "status": "scaffold changed" if changed else "scaffold"})
        if changed:
            say(f, "note", f"{name}/{path}", "scaffold_changed", component=component.id, target=f"{base}{source}")


def audit_stale_links(f, repo, name, base, targets):
    """Warns about links into the vendored handbook whose file the release no longer ships, such as those
    of a kit component that a later release removed."""
    release = os.path.normpath(repo / base)
    for root, folders, files in os.walk(repo):
        here = Path(root)
        links = [entry for entry in [*files, *folders] if (here / entry).is_symlink()]
        folders[:] = [d for d in folders if d not in (".git", "node_modules") and d not in links
                      and os.path.normpath(here / d) != release]
        for entry in sorted(links):
            path = here / entry
            rel = path.relative_to(repo).as_posix()
            target = os.path.normpath(path.parent / os.readlink(path))
            if rel in targets or path.exists() or not (target == release or target.startswith(release + os.sep)):
                continue
            say(f, "warning", f"{name}/{rel}", "link_stale", target=Path(target).relative_to(repo).as_posix(),
                path=f"{name}/{rel}")


def vendored_handbook_dir(repo, declaration):
    """The folder of the vendored handbook release: handbook_dir of repository.toml if it says one, else
    the default external/handbook/ if a release lies there, else the one folder up to two levels deep
    whose release names that very folder as its handbook_dir in kit.json (such as dist/handbook/ of a
    handbook repository that follows its own release). The handbook's parameter handbook_dir is thus
    stated once, in handbook.toml."""
    if declaration and "handbook_dir" in declaration:
        return declaration["handbook_dir"]
    if (repo / DEFAULT_HANDBOOK_DIR / KIT_FILE).is_file():
        return DEFAULT_HANDBOOK_DIR
    found = []
    for first in sorted(p for p in repo.iterdir() if p.is_dir() and not p.is_symlink() and p.name not in TOOL_FOLDERS):
        for folder in [first, *sorted(p for p in first.iterdir() if p.is_dir() and not p.is_symlink())]:
            rel = folder.relative_to(repo).as_posix() + "/"
            try:
                kit = json.loads((folder / KIT_FILE).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(kit, dict) and kit.get("handbook_dir") == rel and (folder / oc_release.MANIFEST).is_file():
                found.append(rel)
    return found[0] if len(found) == 1 else DEFAULT_HANDBOOK_DIR


def apply(repo, check, out):
    """Links reference components and copies scaffold components into a repository.

    Prints one line per target to out and returns the findings: every problem is an error, every
    change and every kept or skipped target a note.
    """
    repo, findings, events = Path(repo).resolve(), Findings(), Findings()
    schemas, registry = load_schemas(TOOL_ROOT)
    declaration = read_declaration(repo, schemas, registry, findings, repo.name,
                                   missing=f"has no {REPOSITORY_FILE}; declare the repository first "
                                   f"({spec_doc('profiles.md', 'repository declaration')})")
    base = vendored_handbook_dir(repo, declaration)
    release = repo / base
    vendor_hint = VENDOR_HINT.format(folder=f"{repo.name}/{base}")

    def done_with(result):
        result.items = events.items + findings.items
        return result

    problem = handbook_folder_problem(repo, base) if declaration is not None else None
    if problem:
        findings.error(f"{repo.name}/{base}", f"the folder of the vendored handbook cannot be used: {problem}",
                       f"Vendor the handbook release as a real folder at {repo.name}/{base} (vendir sync), not "
                       "as a link to another place.")
        findings.print(out)
        return done_with(Findings())
    if declaration is not None and "handbook_dir" not in declaration and not (release / oc_release.MANIFEST).is_file():
        findings.error(f"{repo.name}/{base}", "no handbook release here, and none found up to two levels deep "
                       "that names its own folder in kit.json",
                       f"Vendor the handbook release into {repo.name}/{base} (vendir sync), or name its folder as "
                       f'handbook_dir = "<folder>/" in {REPOSITORY_FILE}.')
        findings.print(out)
        return done_with(Findings())
    if declaration is not None:
        for problem in oc_release.verify(release):
            findings.error(f"{repo.name}/{base}", problem, vendor_hint)
    if findings.count("error"):
        findings.print(out)
        return done_with(Findings())
    try:
        kit = json.loads((release / KIT_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kit = None
    if kit is None or not validate(schemas, registry, "kit.schema.json", kit, f"{repo.name}/{base}{KIT_FILE}",
                                   findings):
        if kit is None:
            findings.error(f"{repo.name}/{base}", f"the release has no readable {KIT_FILE}",
                           f"Vendor a complete handbook release, built by handbook.py build, into {repo.name}/{base}.")
        findings.print(out)
        return done_with(Findings())
    if kit["handbook_dir"] != base:
        findings.error(f"{repo.name}/{REPOSITORY_FILE}", f"handbook_dir is {base}, but the release was built for "
                       f"{kit['handbook_dir']}; the generated files name that folder, so both must match",
                       f'Vendor the release into {kit["handbook_dir"]} and remove handbook_dir from {REPOSITORY_FILE} '
                       f'(or set it to "{kit["handbook_dir"]}"), or build the handbook with the parameter '
                       f'handbook_dir = "{base}".')
        findings.print(out)
        return done_with(Findings())
    deselected = set(declaration.get("kit", {}).get("deselect", []))
    for cid in sorted(deselected - {c["id"] for c in kit["components"]}):
        findings.warning(f"{repo.name}/{REPOSITORY_FILE}", f"kit.deselect: {cid} is not a component of the release",
                         f"Remove {cid} from kit.deselect in {REPOSITORY_FILE}.")
    problems, done = 0, {"linked": 0, "copied": 0, "licences": 0}

    def problem(path, message, hint):
        nonlocal problems
        problems += 1
        print(f"problem: {path}: {message}", file=out)
        events.error(path, message, hint)

    def note(label, path, text):
        print(f"{label}: {path}{text}", file=out)
        events.note(path, f"{label}{text}")

    write_hint = "Make the folder writable for the tool and run handbook.py apply again."
    for component in kit["components"]:
        cid = component["id"]
        if cid in deselected or not applies(component["applies_to"], declaration):
            note("skipped", cid, f" ({'deselected' if cid in deselected else 'does not apply'})")
            continue
        for target in component["targets"]:
            path, vendored = safe_path(target["path"]), release / target["source"]
            unsafe = target_problem(repo, path, base)
            if unsafe or safe_path(target["source"]) is None or not vendored.is_file():
                problem(target["path"], unsafe or f"its source {target['source']} is not part of the release",
                        f"Correct the target of {cid} in the handbook's component.toml and build the handbook "
                        f"again, or add {cid} to kit.deselect in {REPOSITORY_FILE}.")
                continue
            dest = repo / path
            try:
                if component["delivery"] == "reference":
                    link = os.path.relpath(vendored, dest.parent.resolve())
                    state = link_state(dest, vendored)
                    if state == "ok":
                        note("ok", path, f" -> {link}")
                    elif state == "missing" and not check:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.symlink_to(link)
                        done["linked"] += 1
                        note("linked", path, f" -> {link}")
                    elif state == "missing":
                        problem(path, f"{state} -> {link}", "Run handbook.py apply without --check.")
                    elif state == "not a link" and link_as_text(dest, link):
                        problem(path, f"a text file that holds the link {link}: Git checked the symbolic link "
                                "out as a file; kept", SYMLINK_HINT.format(path=path, cid=cid,
                                                                             declaration=REPOSITORY_FILE))
                    else:
                        problem(path, f"{state} -> {link}; kept, remove it or deselect {cid}",
                                f"Remove {path} and run handbook.py apply again, or add {cid} to kit.deselect "
                                f"in {REPOSITORY_FILE}.")
                elif dest.exists() or dest.is_symlink():
                    note("kept", path, f" (scaffold of {cid}, owned by the repository)")
                elif check:
                    note("would copy", path, f" (scaffold of {cid})")
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    create_file(dest, vendored.read_bytes())
                    dest.chmod(vendored.stat().st_mode & 0o777)
                    done["copied"] += 1
                    note("copied", path, f" (scaffold of {cid})")
            except OSError as error:
                problem(path, f"cannot be written: {error.strerror or error}", write_hint)
    unsafe = licences_problem(repo)
    releases = vendored_releases(repo, base)
    # The licence texts of the vendored releases, and those of the repository's own sources that it names
    # but keeps elsewhere, such as src/fonts/OFL-1.1.txt of a brand.
    for text, origin in (missing_licences(repo, releases) + source_licences(repo, releases)) if not unsafe else []:
        rel = f"LICENSES/{text.name}"
        of = f" (licence text of {(origin or text.parent).relative_to(repo).as_posix()}/)"
        if check:
            note("would copy", rel, of)
            continue
        try:
            (repo / "LICENSES").mkdir(exist_ok=True)
            create_file(repo / rel, text.read_bytes())
            done["licences"] += 1
            note("copied", rel, of)
        except OSError as error:
            problem(rel, f"cannot be written: {error.strerror or error}", write_hint)
    if unsafe:
        problem("LICENSES", f"{unsafe}; no licence texts copied",
                "Make LICENSES/ a folder inside the repository and run handbook.py apply again.")
    findings.print(out)
    mode = "apply --check" if check else "apply"
    print(f"{mode}: {repo.name}: {done['linked']} linked, {done['copied']} copied, {done['licences']} "
          f"licence text(s), {problems} problem(s)", file=out)
    return done_with(Findings())


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def scope_cell(scope):
    return "*" if scope == "*" else ", ".join(scope)


def status_text(t, status):
    """A status of the report in the handbook's language; the JSON report keeps the English one."""
    if status.startswith("exception until "):
        return t("status_exception_until", date=status[len("exception until "):])
    key = "status_" + status.replace(" ", "_")
    return t(key) if key in t.base else status


def render_report(report, t, findings=None):
    """The conformance report in Markdown, with the labels of the handbook's language (t, a Locale);
    findings, the Finding items of the audit, give its findings and hints in that language too."""
    s, none, nothing = report["summary"], t("none"), t("report_nothing")
    if findings is None:
        rows = [[t(f"level_{i['level']}"), i["where"], i["message"], i.get("hint", "")]
                for i in report["findings"] if i["level"] in ("error", "warning")]
        notes = [[i["where"], i["message"]] for i in report["findings"] if i["level"] == "note"]
    else:
        rows = [[t(f"level_{item.level}"), item.where, *localised_finding(item, t)]
                for item in findings if item.level in ("error", "warning")]
        rows = [[*row[:3], row[3] or ""] for row in rows]
        notes = [[item.where, localised_finding(item, t)[0]] for item in findings if item.level == "note"]
    blocks = [
        f"# {t('report_title', organisation=report['organisation'])}",
        "\n".join([
            f"- {t('report_handbook')}: {report['release']['name']} {report['release']['version']}",
            f"- {t('report_catalogue')}: {report['standard']['name']} {report['standard']['version']}",
            f"- {t('report_packs')}: {', '.join(report['packs'])}",
            f"- {t('report_date')}: {report['date']}",
            f"- {t('report_result', errors=s['errors'], warnings=s['warnings'])}",
        ]),
        f"## {t('report_findings')}",
        table([t("report_level"), t("report_where"), t("report_finding"), t("report_hint")], rows)
        if rows else none,
        *([f"## {t('report_notes')}", table([t("report_where"), t("report_finding")], notes)] if notes else []),
        f"## {t('exceptions')}",
        table(
            [t("report_rule"), t("report_revision"), t("scope"), t("granted"), t("expires"), t("report_status"),
             t("reason")],
            [[e["rule"], e.get("revision", "-"), scope_cell(e["scope"]), e.get("granted", "-"), e.get("expires", "-"),
              status_text(t, e["status"]), e["reason"]] for e in report["exceptions"]],
        ) if report["exceptions"] else none,
        f"## {t('explanations')}",
        table([t("report_rule"), t("scope"), t("reason")],
              [[e["rule"], scope_cell(e["scope"]), e["reason"]] for e in report["explanations"]])
        if report["explanations"] else none,
        f"## {t('report_kit')}",
        table([t("report_component"), t("report_kind"), t("report_delivery"), t("report_licence"),
               t("report_implements"), t("report_replaces")],
              [[c["id"], c["kind"], c["delivery"], c["licence"] or t("report_release_licence"),
                ", ".join(c["implements"]) or "-", c["replaces"] or "-"] for c in report["components"]])
        if report["components"] else none,
    ]
    if report["repositories"]:
        blocks.append(f"## {t('report_repositories')}")
    for repo in report["repositories"]:
        pinned = repo["handbook"]
        pin = nothing if pinned is None else (
            f"{pinned['name']} {pinned['version']} "
            f"({t('report_verified') if pinned['verified'] else t('report_not_verified')})"
        )
        links = ", ".join(f"`{k['path']}` {status_text(t, k['status'])}" for k in repo["kit"])
        blocks += [
            f"### {repo['name']}",
            "\n".join([
                f"- {t('report_declaration')}: " + (f"{', '.join(repo['kind'])}, {repo['visibility']}"
                                                      if repo["kind"] else t("report_no_declaration")),
                f"- {t('report_pinned')}: {pin}",
                f"- {t('report_not_applying')}: {', '.join(repo['rules_not_applying']) or nothing}",
                f"- {t('report_org_explanations')}: {', '.join(repo['explanations']) or nothing}",
                f"- {t('report_org_exceptions')}: {', '.join(repo['exceptions']) or nothing}",
                f"- {t('report_params')}: " + (", ".join(
                    f"`{p['name']} = {p['value']}` {status_text(t, p['status'])}" for p in repo.get("params", []))
                    or nothing),
                f"- {t('report_kit_links')}: {links or nothing}",
                f"- {t('report_checks')}: "
                + (", ".join(f"`{c['component']}` {status_text(t, c['status'])}" for c in repo.get("checks", []))
                   or nothing),
            ]),
            table([t("report_rule"), t("report_level"), t("report_status"), t("reason")],
                  [[d["rule"], d["level"] or "?", status_text(t, d["status"]), d["reason"]]
                   for d in repo["deviations"]])
            if repo["deviations"] else t("report_no_deviations"),
        ]
    return "\n\n".join(blocks) + "\n"


# Starting a handbook or a repository


LICENCE_ID = re.compile(r"^(LicenseRef-[A-Za-z0-9.-]+|[A-Za-z0-9][A-Za-z0-9.+-]*)$")
RELEASE_NAME = re.compile(r"^[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)+$")
REPOSITORY_NAME = re.compile(r"^[A-Za-z0-9._-]+$")
GIT_URL = re.compile(r"^([a-z][a-z0-9+.-]*://|[\w.-]+@[\w.-]+:)")
TAG = re.compile(r"^v(?P<version>(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?)$")
KINDS = ("code", "docs", "assets", "data", "infra")
GITATTRIBUTES = ("# Text files keep LF line endings in every checkout, also on Windows, so that the hashes of\n"
                 "# vendored and built releases match their manifests.\n"
                 "* text=auto eol=lf\n")


def wrapped(text, prefix=""):
    """A paragraph or list item of a written Markdown file, wrapped at 100 characters."""
    return textwrap.fill(text, width=100, initial_indent=prefix, subsequent_indent=" " * len(prefix),
                         break_long_words=False, break_on_hyphens=False)


EXPLANATION_COMMENT = ("# Deviations of this repository from SHOULD rules of the handbook (spec/deviations.md of\n"
                       "# handbook-base): one [[explanation]] per rule, with a reason that is not empty. A deviation\n"
                       "# from a MUST rule needs only an exception in exceptions.toml of the organisation whose scope\n"
                       "# covers this repository; it is not repeated here.\n"
                       "# [[explanation]]\n"
                       '# rule = "DOC-8"\n'
                       '# reason = "The scanned minutes keep the names the archive\'s scanner gives them."\n'
                       "# revision = 1   # optional: the revision of the rule the reason was given for\n")


def base_labels(catalogue, language, findings):
    """The labels of the catalogue in a language, for the files that init and init-repository write."""
    folders = [folder for folder in (catalogue / "locales", TOOL_ROOT / "locales")
               if (folder / f"{CANONICAL}.toml").is_file()]
    return Locale(folders[:1], language, findings)


class UsageError(Exception):
    """A wrong command line, or a target the command cannot work on: exit code 2."""

    def __init__(self, message, hint=None):
        super().__init__(message)
        self.message, self.hint = message, hint


def toml_string(value):
    """A TOML basic string; JSON's escapes are valid in TOML."""
    return json.dumps(value, ensure_ascii=False)


def toml_value(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(v) for v in value) + "]"
    return toml_string(str(value))


def source_spec(source, ref, folder, what):
    """(vendir contents of a release, its version or None) for a path or a Git URL with a tag."""
    if GIT_URL.match(source):
        tag = TAG.match(ref or "")
        if not tag:
            raise UsageError(f"--ref {ref} is not a release tag vX.Y.Z",
                             f"Pass the tag of a release of {what} with --ref, such as --ref v{base_version()}.")
        contents = [f"git:\n  url: {json.dumps(source)}\n  ref: {json.dumps(ref)}\n  depth: 1",
                    'includePaths:\n  - "dist/**/*"', "newRootPath: dist"]
        return contents, tag["version"]
    path = Path(os.path.abspath(source)).resolve()
    if not path.is_dir():
        raise UsageError(f"--source {source} is neither a folder nor a Git URL",
                         f"Pass the dist/ folder of {what} or its Git URL with --source.")
    folder = Path(os.path.abspath(folder)).resolve()
    shared = Path(os.path.commonpath([path, folder]))
    if shared in (Path(shared.anchor), Path.home().resolve()) or linked_worktree(path) or linked_worktree(folder):
        # Only the root or the home folder in common, such as a temporary copy, or a linked Git worktree,
        # which goes away: a relative path would hold only there, so the path is absolute and marked as
        # one of this machine.
        return [f"# A folder of this machine only (a temporary copy or a Git worktree): replace it with the\n"
                f"# Git source of the release before others use this repository.\n"
                f"directory:\n  path: {json.dumps(path.as_posix())}"], None
    relative = Path(os.path.relpath(path, folder)).as_posix()
    return [f"directory:\n  path: {json.dumps(relative)}"], None


def linked_worktree(path):
    """Whether path, or the nearest folder above it that exists, lies in a linked Git worktree (git
    worktree add), whose folder goes away with it."""
    path = Path(path)
    while not path.is_dir() and path != path.parent:
        path = path.parent
    own = git(path, "rev-parse", "--path-format=absolute", "--git-dir")
    common = git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return bool(own and common) and Path(own).resolve() != Path(common).resolve()


def vendir_yml(entries, comment=""):
    """vendir.yml that vendors each (folder, name, contents) entry into folder/name."""
    lines = ["# Vendored releases (https://carvel.dev/vendir/): vendir sync writes them and vendir.lock.yml.",
             "# To update one, change its ref (or the folder it is copied from) after reading its CHANGELOG,",
             "# then run vendir sync and the checks again.",
             "apiVersion: vendir.k14s.io/v1alpha1", "kind: Config", "directories:"]
    for folder in dict.fromkeys(entry[0] for entry in entries):
        lines += [f"  - path: {json.dumps(folder)}", "    contents:"]
        for _, name, contents in (entry for entry in entries if entry[0] == folder):
            lines.append(f"      - path: {json.dumps(name)}")
            for block in contents:
                lines += ["        " + line for line in block.split("\n")]
    return "\n".join(lines) + "\n" + comment


def placeholder_licence(licence, what="the organisation's own texts"):
    if licence.startswith("LicenseRef-"):  # own terms: there is no text to fetch
        return (f"{PLACEHOLDER}: replace this whole file.\n\n"
                f"This file stands for the terms of {licence}, the licence of {what}.\n"
                "Replace it with the terms the organisation chose, such as \"All rights reserved.\"\n"
                "Choosing them is a legal decision of the organisation.\n")
    return (f"{PLACEHOLDER}: replace this whole file.\n\n"
            f"This file stands for the text of {licence}, the licence of {what}.\n"
            f"Replace it with the full text from https://spdx.org/licenses/{licence}.html.\n"
            "Choosing the licence is a legal decision of the organisation.\n")


def is_placeholder(path):
    """Whether a file is a licence placeholder that init wrote and nobody replaced yet."""
    try:
        return path.read_bytes().startswith(PLACEHOLDER.encode())
    except OSError:
        return False


GIT_SECONDS = 10


def git(folder, *args):
    """The output of a Git command in folder, or None without Git or without an answer."""
    try:
        result = subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True,
                                timeout=GIT_SECONDS, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 and result.stdout.strip() else None


def repository_name(folder):
    """(name, where it came from) of the repository in folder: the Git remote origin, else the folder
    of the main working tree (so that a linked worktree does not lend its name), else the folder."""
    if folder.is_dir() and git(folder, "rev-parse", "--show-toplevel") is not None and \
            Path(git(folder, "rev-parse", "--show-toplevel")).resolve() == folder.resolve():
        remote = git(folder, "remote", "get-url", "origin")
        if remote:
            name = re.sub(r"\.git$", "", remote.rstrip("/").replace(":", "/").rsplit("/", 1)[-1])
            if REPOSITORY_NAME.match(name):
                return name, "the Git remote origin"
        common = git(folder, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if common:
            common = Path(common)
            name = common.parent.name if common.name == ".git" else re.sub(r"\.git$", "", common.name)
            if REPOSITORY_NAME.match(name):
                return name, "the main working tree of its Git repository"
    return folder.name, "the folder name"


def declared_params(root, packs):
    """{name: (declaration, rule or component)} of the rules and kit components of the packs in root."""
    found = {}
    for path in sorted((root / "catalog" / "rules").glob(f"*/*.{CANONICAL}.md")):
        try:
            meta, _ = parse_rule_file(path)
        except ValueError:
            continue
        if meta.get("pack") in packs and meta.get("status") in APPLIES:
            for name, spec in meta.get("params", {}).items():
                found.setdefault(name, (spec, meta["id"]))
    for path in sorted((root / "kit").glob("*/component.toml")):
        meta = tomllib.loads(path.read_text(encoding="utf-8"))
        if meta.get("pack") in packs:
            for name, spec in meta.get("options", {}).items():
                found.setdefault(name, (spec, meta["id"]))
    return found


def write_files(folder, files, findings, out):
    """Creates each file that does not exist yet; never replaces anything. Returns (written, kept)."""
    written = kept = 0
    for rel, content in files.items():
        path = folder / rel
        if path.exists() or path.is_symlink():
            kept += 1
            print(f"kept: {rel} (exists)", file=out)
            findings.note(rel, "kept, it exists")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        create_file(path, content if isinstance(content, bytes) else content.encode("utf-8"))
        written += 1
        print(f"written: {rel}", file=out)
        findings.note(rel, "written")
    return written, kept


def check_target_folder(folder, target, force):
    if folder.exists() and not folder.is_dir():
        raise UsageError(f"{target} is not a folder", "Pass a new or empty folder.")
    if folder.is_dir() and any(folder.iterdir()) and not force:
        raise UsageError(f"{target} is not empty",
                         "Pass a new or empty folder, or --force to add only the missing files; init never "
                         "replaces a file.")


def init(args, out):
    """Writes a minimal handbook repository that check and build pass once handbook-base is vendored."""
    findings, folder = Findings(), Path(os.path.abspath(args.dir))
    name, copyright_line = args.name.strip(), args.copyright.strip()
    if not name:
        raise UsageError("--name is empty", 'Pass the name of the organisation, such as --name "Example Co".')
    if not LANG.match(args.language):
        raise UsageError(f"--language {args.language} is not a BCP 47 language tag",
                         "Pass a language tag such as --language en, de or es-419.")
    if not LICENCE_ID.match(args.licence):
        raise UsageError(f"--licence {args.licence} is not an SPDX identifier",
                         "Pass the licence of the organisation's own texts, such as --licence CC-BY-4.0, or "
                         "--licence LicenseRef-<name> for terms of its own.")
    if not copyright_line or "\n" in copyright_line:
        raise UsageError("--copyright is not one line", 'Pass the copyright line, such as --copyright "2026 Example Co".')
    release = args.release or f"{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}/handbook"
    if not RELEASE_NAME.match(release):
        raise UsageError(f"the release name {release} is not <owner>/<repository>",
                         "Pass the release name with --release, such as --release example-co/handbook.")
    contents, version = source_spec(args.source, args.ref, folder, "handbook-base")
    catalogue = TOOL_ROOT
    if version is not None and not (catalogue / "catalog" / "catalog.toml").is_file():
        raise UsageError(f"this {TOOL} belongs to a handbook release, which holds no catalogue",
                         f"Run init with {TOOL} of a release of handbook-base, or pass the dist/ folder of one "
                         "with --source.")
    if version is None:  # a folder: its catalogue is the one that will be vendored
        catalogue = Path(os.path.abspath(args.source))
        if not (catalogue / "catalog" / "catalog.toml").is_file() or not (catalogue / "VERSION").is_file():
            raise UsageError(f"--source {args.source} holds no release of handbook-base",
                             "Pass the dist/ folder of a release of handbook-base, which holds catalog/ and VERSION.")
        version = (catalogue / "VERSION").read_text(encoding="utf-8").strip()
    available = list(tomllib.loads((catalogue / "catalog" / "catalog.toml").read_text(encoding="utf-8"))["packs"])
    packs = list(dict.fromkeys(["core", *(p.strip() for p in args.packs.split(",") if p.strip())]))
    unknown = [pack for pack in packs if pack not in available]
    if unknown:
        raise UsageError(f"--packs: {', '.join(unknown)} not in the catalogue",
                         f"Choose packs from {', '.join(available)}, such as --packs core,software.")
    check_target_folder(folder, args.dir, args.force)

    params = []
    for key, (spec, owner) in sorted(declared_params(catalogue, packs).items()):
        choice = f" One of {', '.join(map(str, spec['enum']))}." if "enum" in spec else ""
        params.append(f"# {key} = {toml_value(spec['default'])}   # {owner}: {spec.get('description', '')}{choice}")
    holders = toml_string(copyright_line)
    handbook_toml = "\n".join([
        f"# The handbook profile of {name} (external/handbook-base/spec/profiles.md), started by handbook.py init.",
        f"packs = {toml_value(packs)}",
        "",
        "[standard]",
        'source = "external/handbook-base"   # the catalogue release, vendored by vendir; its VERSION is the catalogue\'s',
        f"language = {toml_string(args.language)}",
        "",
        "[organisation]",
        f"name = {toml_string(name)}",
        f"copyright = {holders}",
        f"licence = {toml_string(args.licence)}   # the licence of the organisation's own texts; LICENSES/{args.licence}.txt",
        "",
        "[release]",
        f"name = {toml_string(release)}   # the version of the release is in VERSION",
        "",
        "[params]",
        "# The parameters of the rules and kit components of the packs, with their defaults; remove the",
        "# # of a line to set a value.",
        *params,
    ]) + "\n"
    exceptions_toml = "\n".join([
        f"# Deviations of {name} from its handbook (external/handbook-base/spec/deviations.md). An explanation",
        "# leaves a SHOULD rule with a reason; an exception leaves a MUST rule with a reason. Only rule,",
        "# scope and reason are required; the rest records what the organisation's governance asks for.",
        "# Examples:",
        "#",
        "# [[explanation]]",
        '# rule = "GIT-1"',
        '# scope = ["website"]',
        '# reason = "Content edits come from the editor of the hosting, which writes its own commit messages."',
        "#",
        "# [[exception]]",
        '# rule = "AGT-4"',
        '# scope = ["deploy-bot"]',
        '# reason = "The repository only deploys the static website, so merging is deploying."',
        "# revision = 1        # optional: a newer revision of the rule asks for a review",
        '# risk = "A faulty merge reaches the live website without a separate release step."',
        '# mitigation = "Branch protection with a required preview check; a rollback is one revert."',
        '# approver = "Owner"',
        "# granted = 2026-02-01",
        "# expires = 2027-02-01  # optional: the audit warns 30 days before",
    ]) + "\n"
    if args.repository:
        repository = args.repository
        if not REPOSITORY_NAME.match(repository):
            raise UsageError(f"--repository {repository} has other characters than letters, digits, '.', '_' "
                             "and '-'", "Pass the name of the handbook repository, such as --repository handbook.")
    else:
        repository, origin = repository_name(folder)
        if not REPOSITORY_NAME.match(repository):
            repository, origin = "handbook", "the default"
        findings.note(REPOSITORY_FILE, f"the repository's name {repository} comes from {origin}",
                      "Pass --repository <name> to name it otherwise.")
    tool = "python3 external/handbook-base/tools/handbook.py"
    t = base_labels(catalogue, args.language, findings)  # the files people read follow the handbook's language
    agents_md = "\n\n".join([
        f"# AGENTS.md – {repository}",
        wrapped(t("agents_read_handbook", organisation=name)),
        f"## {t('commands')}",
        "\n".join(wrapped(f"`{command}` – {t(key)}", "- ") for command, key in [
            ("vendir sync", "command_vendir"),
            (f"{tool} check . --json", "command_check"),
            (f"{tool} build .", "command_build"),
            (f"{tool} apply .", "command_apply"),
            (f"{tool} apply . --check", "command_apply_check"),
            (f"{tool} audit . . ../<repository> --markdown conformance.md", "command_audit_all"),
        ]),
        f"## {t('hard_rules')}",
        "\n".join([wrapped(t('rule_generated'), "- "), wrapped(t('rule_version'), "- ")]),
        wrapped(t("agents_deviations")),
    ]) + "\n"
    readme_md = "\n\n".join([
        f"# {t('handbook', organisation=name)}",
        wrapped(t("readme_intro", organisation=name, version=version)),
        "\n".join(wrapped(f"`{file}`: {t(key)}", "- ") for file, key in [
            ("handbook.toml", "readme_profile"), ("exceptions.toml", "readme_exceptions"),
            ("rules/`, `amend/`, `kit/", "readme_rules"), ("VERSION", "readme_version"),
        ]),
        t("readme_commands"),
    ]) + "\n"
    changelog_md = "\n\n".join([
        f"# {t('changelog')}",
        wrapped(t("changelog_intro")),
        "## [0.1.0]",
        f"### {t('changelog_added')}",
        wrapped(t("changelog_first", organisation=name, version=version, packs=", ".join(packs)), "- "),
    ]) + "\n"
    repository_toml = "\n".join([
        "# The declaration of this repository (external/handbook-base/spec/profiles.md): the handbook repository",
        "# follows its own handbook like every other repository.",
        f"name = {toml_string(repository)}",
        'kind = ["docs"]',
        f"visibility = {toml_string(args.visibility)}",
    ]) + "\n\n" + EXPLANATION_COMMENT
    reuse_toml = "\n".join([
        "# Licences of this repository (REUSE 3.3, https://reuse.software): the organisation's own files",
        "# carry its licence. The vendored releases in external/ and the built release in dist/ carry their",
        "# own REUSE.toml, which \"closest\" leaves in charge of their files; REUSE reads the licence texts of",
        "# all of them from LICENSES/.",
        "version = 1",
        "",
        "[[annotations]]",
        'path = "**"',
        'precedence = "closest"',
        f"SPDX-FileCopyrightText = {holders}",
        f"SPDX-License-Identifier = {toml_string(args.licence)}",
    ]) + "\n"
    own_handbook = "\n".join([
        "      # After the first build this repository follows its own release like every other one:",
        "      # remove the # of the next three lines, run vendir sync and then handbook.py apply. Once",
        "      # it is published, use the Git source of its latest release tag instead.",
        "      # - path: handbook",
        "      #   directory:",
        "      #     path: dist",
    ]) + "\n"
    files = {
        "handbook.toml": handbook_toml,
        "VERSION": "0.1.0\n",
        "exceptions.toml": exceptions_toml,
        "repository.toml": repository_toml,
        "AGENTS.md": agents_md,
        "README.md": readme_md,
        "CHANGELOG.md": changelog_md,
        ".gitattributes": GITATTRIBUTES,
        "REUSE.toml": reuse_toml,
        "vendir.yml": vendir_yml([("external", "handbook-base", contents)], own_handbook),
    }
    shipped = TOOL_ROOT / "LICENSES" / f"{args.licence}.txt"
    files[f"LICENSES/{args.licence}.txt"] = shipped.read_bytes() if shipped.is_file() else placeholder_licence(args.licence)
    for text in sorted((TOOL_ROOT / "LICENSES").glob("*.txt")):  # the vendored base needs them in LICENSES/
        files.setdefault(f"LICENSES/{text.name}", text.read_bytes())
    folder.mkdir(parents=True, exist_ok=True)
    written, kept = write_files(folder, files, findings, out)
    if is_placeholder(folder / "LICENSES" / f"{args.licence}.txt"):  # not for a kept text of the people
        findings.warning(f"LICENSES/{args.licence}.txt", "is a placeholder, not a licence text",
                         f"Replace LICENSES/{args.licence}.txt with the text of {args.licence} before the first "
                         "release; the organisation chooses the terms.")
        print(f"warning: LICENSES/{args.licence}.txt is a placeholder: replace it with the text of "
              f"{args.licence}", file=out)
    print(f"init: {args.dir}: {written} file(s) written, {kept} kept; next: vendir sync, then "
          f"{tool} check . and build .", file=out)
    return 0, findings


def init_repository(args, out):
    """Writes repository.toml, AGENTS.md and optionally vendir.yml of a consuming repository."""
    findings, folder = Findings(), Path(os.path.abspath(args.repo))
    if folder.exists() and not folder.is_dir():
        raise UsageError(f"{args.repo} is not a folder", "Pass the folder of the repository.")
    name, origin = (args.name, None) if args.name else repository_name(folder)
    if origin:
        findings.note(REPOSITORY_FILE, f"the repository's name {name} comes from {origin}",
                      "Pass --name <name> to name it otherwise.")
    if not REPOSITORY_NAME.match(name):
        raise UsageError(f"the repository name {name} has other characters than letters, digits, '.', '_' "
                         "and '-'", "Pass the repository's name with --name.")
    kinds = list(dict.fromkeys(k.strip() for k in args.kind.split(",") if k.strip()))
    if not kinds or any(kind not in KINDS for kind in kinds):
        raise UsageError(f"--kind {args.kind} is not a list of {', '.join(KINDS)}",
                         "Pass what the repository holds, such as --kind code,docs.")
    base = args.handbook_dir
    if not base.endswith("/") or safe_path(base) is None or base.startswith("./") or "//" in base:
        raise UsageError(f"--handbook-dir {base} is not a folder inside the repository ending in /",
                         f"Pass a folder such as --handbook-dir {DEFAULT_HANDBOOK_DIR}.")
    lines = [
        "# The declaration of this repository (spec/profiles.md of handbook-base).",
        f"name = {toml_string(name)}",
        f"kind = {toml_value(kinds)}",
        f"visibility = {toml_string(args.visibility)}",
    ]
    if base != DEFAULT_HANDBOOK_DIR:  # the search of apply skips tool folders and stops two levels deep
        lines.append(f"handbook_dir = {toml_string(base)}   # the folder of the vendored handbook release")
    files = {REPOSITORY_FILE: "\n".join(lines) + "\n\n" + EXPLANATION_COMMENT}
    if args.source:
        parent, _, leaf = base.rstrip("/").rpartition("/")
        if not parent:
            raise UsageError(f"--handbook-dir {base} has no parent folder for vendir",
                             "Vendir manages a whole folder: pass a handbook folder below one, such as "
                             f"{DEFAULT_HANDBOOK_DIR}, or write vendir.yml by hand.")
        contents, _ = source_spec(args.source, args.ref, folder, "the organisation's handbook")
        files["vendir.yml"] = vendir_yml([(parent, leaf, contents)])
    # The language: given, else of the handbook release in --source, vendored in the repository or this
    # tool's, else of the profile in the current folder, from which init-repository usually runs.
    language = (args.language or manifest_language(args.source) or manifest_language(folder / base)
                or manifest_language(TOOL_ROOT) or profile_language(Path.cwd()) or CANONICAL)
    if not LANG.match(language):
        raise UsageError(f"--language {language} is not a BCP 47 language tag",
                         "Pass the language of the handbook, such as --language en or de.")
    if bool(args.licence) != bool(args.copyright):
        raise UsageError("--licence and --copyright go together",
                         'Pass both for REUSE.toml, such as --licence Apache-2.0 --copyright "2026 Example Co", '
                         "or neither.")
    if args.licence and not LICENCE_ID.match(args.licence):
        raise UsageError(f"--licence {args.licence} is not an SPDX identifier",
                         "Pass the licence of the repository's own files, such as --licence Apache-2.0.")
    if args.copyright and "\n" in args.copyright.strip():
        raise UsageError("--copyright is not one line", 'Pass the copyright line, such as --copyright "2026 Example Co".')
    # The handbook release, from --source or as the release of this tool: its labels, such as an own
    # wording of agents_read that a rule of the organisation asks for, and its scaffolds come first.
    release = next((Path(candidate) for candidate in (args.source, folder / base, TOOL_ROOT)
                    if candidate and Path(candidate).is_dir() and (Path(candidate) / KIT_FILE).is_file()), None)
    t = base_labels(release or TOOL_ROOT, language, findings)
    scaffolds = release_scaffolds(release, {"kind": kinds, "visibility": args.visibility})
    tool = f"python3 {base}tools/handbook.py"
    agents = folder / "AGENTS.md"
    if not agents.exists() and "AGENTS.md" not in scaffolds:
        files["AGENTS.md"] = "\n\n".join([
            f"# AGENTS.md – {name}",
            wrapped(t("agents_read", folder=base)),
            f"## {t('commands')}",
            "\n".join(wrapped(f"`{command}` – {t(key)}", "- ") for command, key in [
                ("vendir sync", "command_vendir"),
                (f"{tool} apply . --check", "command_apply_check"),
                (f"{tool} audit {base} .", "command_audit"),
            ]),
            wrapped(t("agents_deviations")),
        ]) + "\n"
    files[".gitattributes"] = GITATTRIBUTES
    shipped = None
    for rel in [rel for rel in (".gitattributes", "AGENTS.md") if rel in scaffolds]:
        files.pop(rel, None)
        if not (folder / rel).exists():
            print(f"left to the kit: {rel} (scaffold {scaffolds[rel]}, copied by handbook.py apply)", file=out)
            findings.note(rel, f"left to the scaffold {scaffolds[rel]} of the handbook release, which handbook.py "
                          "apply copies")
    if args.licence and "REUSE.toml" in scaffolds:
        findings.note("REUSE.toml", f"left to the scaffold {scaffolds['REUSE.toml']} of the handbook release, "
                      "which handbook.py apply copies")
    elif args.licence:
        holder = toml_string(args.copyright.strip())
        others = [] if (folder / "REUSE.toml").exists() else third_party_folders(folder, args.licence)
        files["REUSE.toml"] = "\n".join([
            "# Licences of this repository (REUSE 3.3, https://reuse.software): its own files carry its licence.",
            "# The vendored releases carry their own REUSE.toml, which \"closest\" leaves in charge of their",
            "# files; REUSE reads the licence texts of all of them from LICENSES/ (handbook.py apply copies them).",
            "version = 1",
            "",
            "[[annotations]]",
            'path = "**"',
            'precedence = "closest"',
            f"SPDX-FileCopyrightText = {holder}",
            f"SPDX-License-Identifier = {toml_string(args.licence)}",
            *(line for rel, licence in others for line in [
                "",
                f"# {rel}/ holds its own licence text {licence}.txt, so its files are not the repository's: add",
                "# their copyright line here (SPDX-FileCopyrightText), as REUSE requires one for every file.",
                "[[annotations]]",
                f"path = {toml_string(rel + '/**')}",
                'precedence = "closest"',
                f"SPDX-License-Identifier = {toml_string(licence)}",
            ]),
        ]) + "\n"
        for rel, licence in others:
            hint = (f"Add SPDX-FileCopyrightText with the copyright line of the files in {rel}/ to its annotation "
                    "in REUSE.toml.")
            findings.warning("REUSE.toml", f"{rel}/ keeps its own licence {licence}, not {args.licence}; its "
                             "annotation lacks the copyright line", hint)
            print(f"warning: REUSE.toml: {rel}/ keeps its own licence {licence}\n  hint: {hint}", file=out)
        # The text from the organisation's handbook release, which carries its own LicenseRef-… terms, else
        # from this tool's release.
        shipped = next((path for path in (Path(root) / "LICENSES" / f"{args.licence}.txt"
                                          for root in (release, TOOL_ROOT) if root) if path.is_file()), None)
        files[f"LICENSES/{args.licence}.txt"] = (shipped.read_bytes() if shipped is not None and not
                                                 is_placeholder(shipped)
                                                 else placeholder_licence(args.licence, "the repository's own files"))
    folder.mkdir(parents=True, exist_ok=True)
    written, kept = write_files(folder, files, findings, out)
    if args.licence and is_placeholder(folder / "LICENSES" / f"{args.licence}.txt"):
        hint = f"Replace LICENSES/{args.licence}.txt with the text of {args.licence}; the organisation chooses the terms."
        findings.warning(f"LICENSES/{args.licence}.txt", "is a placeholder, not a licence text", hint)
        print(f"warning: LICENSES/{args.licence}.txt is a placeholder\n  hint: {hint}", file=out)
    if not args.licence:
        findings.note("REUSE.toml", "not written: pass --licence and --copyright to write it")
    if agents.is_file() and "AGENTS.md" not in files and "AGENTS.md" not in scaffolds:
        text = agents.read_text(encoding="utf-8")
        if ".agents/handbook.md" not in text:
            message = "does not tell agents to read .agents/handbook.md"
            hint = f"Start AGENTS.md with: {t('agents_read', folder=base)}"
            findings.warning("AGENTS.md", message, hint)
            print(f"warning: AGENTS.md {message}\n  hint: {hint}", file=out)
    following = "vendir sync, then" if args.source else f"vendor the handbook release into {base}, then"
    print(f"init-repository: {args.repo}: {written} file(s) written, {kept} kept; next: {following} "
          f"handbook.py apply {args.repo}", file=out)
    return 0, findings


# SPDX identifiers (https://spdx.org/licenses/) of licences that third-party files in a repository often
# carry, such as fonts, icons or vendored code; with LicenseRef-…, a file <identifier>.txt is a licence text.
KNOWN_LICENCES = frozenset("""
0BSD AFL-3.0 AGPL-3.0-only AGPL-3.0-or-later Apache-1.1 Apache-2.0 Artistic-2.0 BlueOak-1.0.0 BSD-1-Clause
BSD-2-Clause BSD-2-Clause-Patent BSD-3-Clause BSD-3-Clause-Clear BSD-4-Clause BSL-1.0 Bitstream-Vera CC-BY-1.0
CC-BY-2.0 CC-BY-2.5 CC-BY-3.0 CC-BY-4.0 CC-BY-NC-4.0 CC-BY-NC-ND-4.0 CC-BY-NC-SA-4.0 CC-BY-ND-4.0 CC-BY-SA-3.0
CC-BY-SA-4.0 CC0-1.0 CDDL-1.0 CECILL-2.1 ECL-2.0 EPL-1.0 EPL-2.0 EUPL-1.1 EUPL-1.2 GFDL-1.3-only
GFDL-1.3-or-later GPL-2.0-only GPL-2.0-or-later GPL-3.0-only GPL-3.0-or-later ISC LGPL-2.0-only
LGPL-2.0-or-later LGPL-2.1-only LGPL-2.1-or-later LGPL-3.0-only LGPL-3.0-or-later LPPL-1.3c MIT MIT-0 MPL-1.1
MPL-2.0 MS-PL MulanPSL-2.0 NCSA ODbL-1.0 ODC-By-1.0 OFL-1.0 OFL-1.1 OFL-1.1-RFN OFL-1.1-no-RFN OSL-3.0 PDDL-1.0
PSF-2.0 PostgreSQL Python-2.0 Ruby UPL-1.0 Ubuntu-font-1.0 Unicode-3.0 Unicode-DFS-2016 Unlicense Vim W3C WTFPL
X11 Zlib ZPL-2.1
""".split())


def licence_text_id(name):
    """The licence identifier of a file name <identifier>.txt that names a known SPDX licence or a
    LicenseRef-…, else None; minutes-2026.txt or python-3.12.txt are no licence texts."""
    if not name.endswith(".txt"):
        return None
    stem = name[:-4]
    return stem if stem in KNOWN_LICENCES or re.match(r"^LicenseRef-[A-Za-z0-9.-]+$", stem) else None


def third_party_folders(folder, licence):
    """[(folder, licence)] of the folders of a repository that keep a licence text of their own other than
    the repository's licence, such as src/fonts/OFL-1.1.txt of a brand: their files are not the
    repository's own. Only the repository's own files count (repository_files), and releases (a folder
    with a manifest.json) are left out; a folder inside one that is found already adds nothing."""
    folder, candidates = Path(folder).resolve(), {}
    if not folder.is_dir():
        return []
    for path in repository_files(folder):
        rel, found = path.parent.relative_to(folder), licence_text_id(path.name)
        if not found or found == licence or not rel.parts or any(
                (folder.joinpath(*rel.parts[:depth]) / oc_release.MANIFEST).is_file()
                for depth in range(1, len(rel.parts) + 1)):
            continue
        candidates.setdefault(rel.as_posix(), found)
    chosen = {}
    for rel in sorted(candidates, key=lambda r: (r.count("/"), r)):
        if not any(rel.startswith(outer + "/") for outer in chosen):
            chosen[rel] = candidates[rel]
    return sorted(chosen.items())


def profile_language(folder):
    """The language of the handbook profile in folder, or None."""
    try:
        language = tomllib.loads((Path(folder) / "handbook.toml").read_text(encoding="utf-8"))["standard"]["language"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return language if isinstance(language, str) and LANG.match(language) else None


def release_scaffolds(release, declaration):
    """{path: component} of the scaffolds of a handbook release that apply to a repository and take the
    place of a file that init-repository would write."""
    try:
        kit = json.loads((release / KIT_FILE).read_text(encoding="utf-8")) if release else {"components": []}
        return {target["path"]: component["id"] for component in kit["components"]
                if component.get("delivery") == "scaffold" and applies(component["applies_to"], declaration)
                for target in component["targets"] if target["path"] in (".gitattributes", "AGENTS.md", "REUSE.toml")}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def manifest_language(folder):
    """The language that the manifest of a handbook release in folder names, or None."""
    try:
        language = json.loads((Path(folder) / oc_release.MANIFEST).read_text(encoding="utf-8")).get("language")
    except (OSError, ValueError, AttributeError, TypeError):
        return None
    return language if isinstance(language, str) else None


# Command line


def compare(expected, actual):
    """Differences between two release folders, byte for byte: [(file, problem)]."""
    def listing(root):
        return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()} if root.is_dir() else {}

    want, have = listing(expected), listing(actual)
    problems = [(rel, "missing") for rel in sorted(set(want) - set(have))]
    problems += [(rel, "not part of the build") for rel in sorted(set(have) - set(want))]
    problems += [
        (rel, "differs") for rel in sorted(set(want) & set(have))
        if want[rel].read_bytes() != have[rel].read_bytes()
    ]
    return problems


def command_build(hb, folder, check, out, err):
    where = hb.rel(Path(os.path.abspath(folder)))  # findings name paths relative to the profile
    if check:
        with tempfile.TemporaryDirectory() as tmp:
            hb.write(Path(tmp))
            hb.findings.print(err)
            problems = compare(Path(tmp), folder)
        for rel, problem in problems:
            print(f"{folder}/{rel}: {problem}", file=err)
            hb.findings.error(f"{where}/{rel}", problem, f"Build again with handbook.py build into {where} "
                              "and commit the result.")
        print(f"build --check: {folder}: {'up to date' if not problems else 'out of date, rebuild it'}", file=out)
        return 1 if problems or hb.findings.count("error") else 0
    folder = Path(os.path.abspath(folder))
    problem = oc_release.replace_problem(folder, hb.release["name"])
    if problem:
        print(f"error: {problem}", file=err)
        hb.findings.error(where, problem, "Pass another folder with --out, or move that folder away if it is "
                          "not needed.")
        return 1
    folder.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{folder.name}-", dir=folder.parent))
    try:
        tmp.chmod(0o755)
        hb.write(tmp)
        if hb.findings.count("error"):
            hb.findings.print(err)
            return 1
        if folder.exists():
            shutil.rmtree(folder)
        tmp.rename(folder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    hb.findings.print(err)
    print(f"build: {folder}: {len(hb.handbook_rules())} rules, {len(hb.kit_components())} kit components", file=out)
    return 0


class Parser(argparse.ArgumentParser):
    """Raises UsageError instead of exiting, so that --json can report a usage error as well."""

    def error(self, message):
        raise UsageError(f"{self.prog}: {message}", f"Run {self.prog} --help for its arguments and options.")


def parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true",
                        help="print one findings object (findings.schema.json of common) instead of text")
    main_parser = Parser(prog=TOOL, description=__doc__.split("\n\n")[0])
    commands = main_parser.add_subparsers(dest="command", required=True)

    def command(name, help_text):
        return commands.add_parser(name, help=help_text, description=help_text, parents=[common])

    init_parser = command("init", "write a minimal handbook repository that checks and builds green")
    init_parser.add_argument("dir", type=Path, help="new or empty folder of the handbook repository")
    init_parser.add_argument("--name", required=True, help="name of the organisation")
    init_parser.add_argument("--licence", required=True,
                             help="SPDX identifier of the licence of the organisation's own texts, or LicenseRef-…")
    init_parser.add_argument("--copyright", required=True, help='copyright line of those texts, such as "2026 Example Co"')
    init_parser.add_argument("--language", default="en", help="BCP 47 language of the handbook (default: en)")
    init_parser.add_argument("--packs", default="core", help="comma-separated packs; core is always added")
    init_parser.add_argument("--release", help="release name <owner>/<repository> (default: <name>/handbook)")
    init_parser.add_argument("--visibility", choices=("private", "public"), default="private",
                             help="visibility of the handbook repository (default: private)")
    init_parser.add_argument("--repository", help="name of the handbook repository (default: from the Git remote "
                             "origin, else the main working tree, else the folder name)")
    init_parser.add_argument("--source", default=STANDARD_URL,
                             help="handbook-base to vendor: a Git URL (default: the official one) or the path of "
                             "the dist/ folder of a release")
    init_parser.add_argument("--ref", default=f"v{base_version()}",
                             help="release tag of a Git source (default: the tag of this tool's release)")
    init_parser.add_argument("--force", action="store_true",
                             help="write into a folder that is not empty; only missing files are written")
    repository_parser = command("init-repository", "write repository.toml and AGENTS.md of a repository")
    repository_parser.add_argument("repo", type=Path, help="folder of the repository")
    repository_parser.add_argument("--kind", required=True, help=f"comma-separated, from {', '.join(KINDS)}")
    repository_parser.add_argument("--visibility", required=True, choices=("private", "public"))
    repository_parser.add_argument("--name", help="name of the repository (default: the folder name)")
    repository_parser.add_argument("--handbook-dir", default=DEFAULT_HANDBOOK_DIR,
                                   help=f"folder of the vendored handbook release (default: {DEFAULT_HANDBOOK_DIR})")
    repository_parser.add_argument("--source", help="also write vendir.yml for the handbook release: a Git URL of "
                                   "the handbook repository or the path of its dist/ folder")
    repository_parser.add_argument("--ref", help="release tag of a Git source, such as v1.0.0")
    repository_parser.add_argument("--language", help="BCP 47 language of the written AGENTS.md (default: the "
                                   "language of the release in --source, else en)")
    repository_parser.add_argument("--licence", help="SPDX identifier of the licence of the repository's own files; "
                                   "with --copyright, REUSE.toml is written")
    repository_parser.add_argument("--copyright", help='copyright line of those files, such as "2026 Example Co"')
    since_help = ("the dist/ folder of the previous release: report rules, areas and kit components that are gone "
                  "without a major version, and new rules; or, when moving an own handbook onto the bases, a text "
                  "file with one old ID per line, optionally followed by the IDs that now carry it")
    check = command("check", "validate a profile and its catalogue")
    check.add_argument("profile", type=Path, help="folder with handbook.toml")
    check.add_argument("--since", type=Path, metavar="DIST|IDS", help=since_help)
    build = command("build", "build the handbook release")
    build.add_argument("profile", type=Path, help="folder with handbook.toml")
    build.add_argument("--out", type=Path, help="release folder (default: dist/ next to handbook.toml)")
    build.add_argument("--check", action="store_true", help="compare a fresh build with --out")
    build.add_argument("--since", type=Path, metavar="DIST|IDS", help=since_help)
    audit_parser = command("audit", "list deviations and audit repositories")
    audit_parser.add_argument("profile", type=Path, help="folder with handbook.toml, or a built handbook release; "
                              "checks run only from a release outside the audited repositories")
    audit_parser.add_argument("repos", type=Path, nargs="*", help="repository folders to audit")
    audit_parser.add_argument("--report", type=Path, metavar="FILE", help="also write the conformance report as JSON")
    audit_parser.add_argument("--markdown", type=Path, metavar="FILE",
                              help="also write the conformance report as Markdown (without --json it goes to stdout)")
    audit_parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today(),
                              help="date to check expiry against (default: today)")
    audit_parser.add_argument("--no-checks", action="store_true",
                              help="run no check of the kit; the report lists them as skipped")
    audit_parser.add_argument("--network", action="store_true",
                              help="also run the checks of the kit that need the network (network = true)")
    audit_parser.add_argument("--strict", action="store_true",
                              help="a hard gate: report as errors also the advice that the audit reported as errors "
                                   "before it became advisory (unknown rules, empty reasons, missing or foreign "
                                   "releases, invalid declarations, broken links, checks that could not run); by default "
                                   "the audit fails only for an unmet MUST rule, a vendored release that does not "
                                   "verify and a looser parameter without a deviation")
    audit_parser.add_argument("--all", action="store_true", dest="complete",
                              help="the repositories given are all of the organisation's: an entry of "
                                   "exceptions.toml that matches none of them is a warning, not a note")
    apply_parser = command("apply", "link and copy the kit components into a repository")
    apply_parser.add_argument("repo", type=Path, help="repository folder with repository.toml")
    apply_parser.add_argument("--check", action="store_true", help="report missing or wrong links only")
    return main_parser


def require_folder(path, what):
    if not Path(path).is_dir():
        hint = (f"Pass {what}." if not str(path).endswith(".json") else
                "--json takes no file: it prints the findings to stdout. Write the conformance report with "
                f"--report {path}.")
        raise UsageError(f"{path} is not a folder", hint)


def run(args, out, err):
    """Runs one command; returns (exit code, findings)."""
    if args.command == "init":
        return init(args, out)
    if args.command == "init-repository":
        return init_repository(args, out)
    if args.command == "apply":
        require_folder(args.repo, "the folder of the repository, with repository.toml")
        findings = apply(args.repo, args.check, out)
        return (1 if findings.count("error") else 0), findings
    require_folder(args.profile, "the folder with handbook.toml; handbook.py init writes a new one")
    for repo in getattr(args, "repos", []):
        require_folder(repo, "the folder of a repository to audit")
    if args.command == "audit" and not (args.profile / "handbook.toml").exists() and (
            args.profile / "rules.json").is_file():
        hb = ReleaseHandbook(args.profile)  # a repository audits itself with its vendored release
    else:
        hb = Handbook(args.profile)
    if getattr(args, "since", None) and hb.loaded and not hb.findings.count("error"):
        if args.since.is_file():
            compare_ids(hb, args.since)  # the IDs of an own handbook before the move onto the bases
        else:
            require_folder(args.since, "the dist/ folder of the previous release, or a text file with one old "
                           "ID per line")
            compare_releases(hb, args.since)
    errors = hb.findings.count("error")
    # The audit reports check errors along with its own findings, as long as the profile loaded.
    if args.command == "check" or (errors and (args.command == "build" or not hb.loaded)):
        hb.findings.print(out if args.command == "check" else err)
        rules = len(hb.handbook_rules()) if hb.loaded else 0
        components = len(hb.kit_components()) if hb.loaded else 0
        print(f"check: {args.profile}: {errors} error(s), {hb.findings.count('warning')} warning(s), "
              f"{rules} rules and {components} kit components in the handbook", file=out)
        return (1 if errors else 0), hb.findings
    if args.command == "build":
        return command_build(hb, args.out or hb.dir / "dist", args.check, out, err), hb.findings
    hb.text = hb.locale(Findings())
    report = audit(hb, args.repos, args.today, checks=not args.no_checks, network=args.network,
                   strict=args.strict, complete=args.complete)
    markdown = render_report(report, hb.text, hb.findings.items)
    out.write(markdown)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
                               newline="\n")
    if args.markdown:
        args.markdown.write_text(markdown, encoding="utf-8", newline="\n")
    print(f"audit: {report['summary']['errors']} error(s), {report['summary']['warnings']} warning(s)", file=err)
    return (1 if report["summary"]["errors"] else 0), hb.findings


def main(argv=None):
    argv = [str(arg) for arg in (sys.argv[1:] if argv is None else argv)]
    as_json = "--json" in argv
    names = ("init", "init-repository", "check", "build", "audit", "apply")
    command = next((arg for arg in argv if arg in names), "")
    out, err = (io.StringIO(), io.StringIO()) if as_json else (sys.stdout, sys.stderr)
    findings, target = Findings(), ""
    try:
        args = parser().parse_args(argv)
        target = str(next(getattr(args, key) for key in ("dir", "repo", "profile") if hasattr(args, key)))
        code, findings = run(args, out, err)
    except UsageError as error:
        findings.error("command line", error.message, error.hint)
        if not as_json:
            print(f"error: {error.message}" + (f"\n  hint: {error.hint}" if error.hint else ""), file=sys.stderr)
        code = 2
    except Exception as error:  # noqa: BLE001 - the tool could not run: exit code 2 with a finding
        traceback.print_exc(file=sys.stderr)
        findings.error(TOOL, f"cannot run: {type(error).__name__}: {error}",
                       "Check that the files and folders the message names can be read and written; otherwise "
                       "report the traceback on stderr as a fault of handbook.py.")
        code = 2
    if as_json:
        data = {"tool": TOOL, "version": base_version(), "command": command, "target": target,
                "ok": not findings.count("error"), "findings": findings.as_json()}
        print(json.dumps(data, indent=2, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # also on Windows, whose console may use another code page
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
