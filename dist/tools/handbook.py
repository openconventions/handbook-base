#!/usr/bin/env python3
"""Checks, builds, audits and applies an organisation's handbook (spec/profiles.md, spec/kit.md).

    handbook.py check <profile-dir>
    handbook.py build <profile-dir> [--out <dist>] [--check]   (default: dist/ next to handbook.toml)
    handbook.py audit <profile-dir> [<repo-dir> ...] [--json <file>] [--today YYYY-MM-DD]
    handbook.py apply <repo-dir> [--check]

The profile directory holds handbook.toml and VERSION, optionally exceptions.toml, own rules under
rules/, own labels under locales/, translations under translations/ and own kit components under
kit/. The catalogue comes from [standard].source, relative to the profile directory: a vendored
release of handbook-base, or the root of handbook-base itself; both hold catalog/, locales/, kit/,
schemas/ and LICENSES/. apply needs no profile: it reads repository.toml of the repository and the
handbook release vendored there.

Python standard library plus jsonschema. Ships next to oc_release.py in every release of
handbook-base.
"""

import argparse
import calendar
import datetime
import fnmatch
import json
import os
import re
import posixpath
import shutil
import string
import sys
import tempfile
import tomllib
from collections import namedtuple
from pathlib import Path

sys.dont_write_bytecode = True  # running from a vendored release must not add __pycache__ to it
sys.path.insert(0, str(Path(__file__).resolve().parent))
import oc_release  # noqa: E402
from jsonschema import Draft202012Validator, FormatChecker  # noqa: E402
from referencing import Registry, Resource  # noqa: E402

STANDARD = "openconventions/handbook-base"
STANDARD_URL = "https://github.com/openconventions/handbook-base"
TOOL_ROOT = Path(__file__).resolve().parent.parent  # holds schemas/ next to tools/
CANONICAL = "en"
APPLIES = ("active", "deprecated")  # statuses whose rules are part of a handbook
SECTIONS = ("Rule", "Why", "Example")
REQUIRED_SECTIONS = ("Rule", "Why")
TRANSLATION_KEYS = {"id", "revision", "title", "short"}
RESERVED_AREAS = {"handbook", "deviations"}  # agents/handbook.md and docs/deviations.md
REPOSITORY_HEADING = "Deviations from the handbook"
REPOSITORY_FILE = "repository.toml"
DEFAULT_HANDBOOK_DIR = "external/handbook/"  # the default of the parameter handbook_dir (AGT-3)
KIT_FILE = "kit.json"
CATALOGUE_LICENCE = "CC-BY-4.0"

RULE_ID = re.compile(r"^(?P<own>X-)?(?P<family>[A-Z]{2,6})-(?P<n>[1-9][0-9]*)$")
RULE_FILE = re.compile(r"^(?P<id>[^.]+)\.(?P<lang>[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)\.md$")
PARAM = re.compile(r"(?<!\$)\{\{\s*([a-z_][a-z0-9_]*)\s*\}\}")  # other {{…}} and ${{…}} stay text
VERSION = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$")
LANG = re.compile(r"^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
ITEM = re.compile(r"^[-*]\s+(?P<id>[^\s:]+):\s*(?P<reason>.*)$")

Finding = namedtuple("Finding", "level where message code", defaults=(None,))


# Helpers


class Findings:
    """Errors, warnings and notes, in the order they were found."""

    def __init__(self):
        self.items = []

    def add(self, level, where, message, code=None):
        self.items.append(Finding(level, str(where), message, code))

    def error(self, where, message, code=None):
        self.add("error", where, message, code)

    def warning(self, where, message, code=None):
        self.add("warning", where, message, code)

    def note(self, where, message):
        self.add("note", where, message)

    def count(self, level):
        return sum(1 for item in self.items if item.level == level)

    def print(self, stream):
        for item in self.items:
            print(f"{item.level}: {item.where}: {item.message}", file=stream)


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


def add_months(date, months):
    years, month = divmod(date.month - 1 + months, 12)
    year, month = date.year + years, month + 1
    return date.replace(year=year, month=month, day=min(date.day, calendar.monthrange(year, month)[1]))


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
        findings.error(where, f"cannot be read: {error.strerror}")
    except tomllib.TOMLDecodeError as error:
        findings.error(where, f"does not parse: {error}")
    return None


def parse_rule_file(path):
    """Returns (front matter, {section: text}); raises ValueError with the reason."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[0].rstrip() != "+++":
        raise ValueError("does not start with a +++ front matter block")
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "+++"), None)
    if end is None:
        raise ValueError("the front matter block is not closed with +++")
    try:
        meta = plain(tomllib.loads("\n".join(lines[1:end])))
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"the front matter does not parse: {error}") from None
    sections, current = {}, None
    for line, in_fence in fenced(lines[end + 1 :]):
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
    """Schemas of the source by file name, resolved by their $id without network access."""
    schemas, resources = {}, []
    for path in sorted((root / "schemas").rglob("*.schema.json")):
        schema = json.loads(path.read_text(encoding="utf-8"))
        resources.append((schema["$id"], Resource.from_contents(schema)))
        if path.parent.name == "v1":
            schemas[path.name] = schema
    return schemas, Registry().with_resources(resources)


def validate(schemas, registry, name, data, where, findings):
    """Validates data against a schema by file name; reports every error. True if valid."""
    validator = Draft202012Validator(schemas[name], registry=registry, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: [str(p) for p in e.absolute_path])
    for error in errors:
        path = "/".join(map(str, error.absolute_path)) or "(root)"
        findings.error(where, f"{path}: {error.message}")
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

    def __call__(self, key, **values):
        label = next((labels[key] for labels in self.chain if key in labels), self.base[key])
        return label.format(**values)


class Rule:
    def __init__(self, rule_id, origin, path, meta, sections, family):
        self.id, self.origin, self.path = rule_id, origin, path
        self.meta, self.sections, self.family = meta, sections, family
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
        return self.meta["delivery"]

    def sources(self):
        """The component's own files that targets deliver (targets with release name release files)."""
        return list(dict.fromkeys(target["source"] for target in self.meta["targets"] if "source" in target))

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
        self.executable = set()
        self._localised = {}
        self.loaded = self._load()

    # Paths and lookups

    def rel(self, path):
        for base in (self.dir, self.source):
            if base is not None and Path(path).is_relative_to(base):
                return Path(path).relative_to(base).as_posix()
        return str(path)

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

    def handbook_rule(self, rule_id, where):
        """The rule if it is part of this handbook; reports an error otherwise."""
        rule = self.rules.get(rule_id)
        if rule is None:
            self.findings.error(where, f"{rule_id} is not a rule of the catalogue or of the profile")
        elif not self.in_handbook(rule):
            reason = (
                f"its pack '{rule.meta['pack']}' is not adopted"
                if rule.meta["pack"] not in self.packs
                else f"its status is '{rule.meta['status']}'"
            )
            self.findings.error(where, f"{rule_id} is not part of this handbook: {reason}")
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
            return str(self.param(name, self.declared[name]["default"])) if name in self.declared else match[0]

        return PARAM.sub(value, text)

    def handbook_dir(self):
        value = str(self.param("handbook_dir", DEFAULT_HANDBOOK_DIR))
        return value if value.endswith("/") else value + "/"

    def validate(self, name, data, where):
        return validate(self.schemas, self.registry, name, data, where, self.findings)

    def locale(self, findings):
        own = self.dir / "locales"
        return Locale([own if own.is_dir() else None, self.source / "locales"],
                      self.profile["standard"]["language"], findings)

    def kit_components(self):
        """The components of this handbook: those of the adopted packs, catalogue first, without
        the catalogue components that an own component replaces."""
        chosen = [c for c in self.components.values() if c.meta["pack"] in self.packs]
        replaced = {c.meta["replaces"] for c in chosen if "replaces" in c.meta}
        chosen = [c for c in chosen if c.id not in replaced]
        return sorted(chosen, key=lambda c: (c.origin != "catalogue", c.id))

    def targets(self, component):
        """[(file in the release, path in the repository)] with parameters filled in."""
        return [
            (f"kit/{component.id}/{target['source']}" if "source" in target else target["release"],
             safe_path(self.fill(target["path"])))
            for target in component.meta["targets"]
        ]

    def generated_paths(self):
        """The files of the release that the build writes for rules, which targets may link to."""
        areas = self.area_keys(self.handbook_rules())
        return {"agents/handbook.md", "docs/deviations.md", "rules.json",
                *(f"{folder}/{area}.md" for folder in ("agents", "docs") for area in areas)}

    # The steps of loading

    def _load(self):
        f = self.findings
        self.profile = read_toml(self.dir / "handbook.toml", f, "handbook.toml")
        if self.profile is None:
            return False
        source = self.profile.get("standard", {}).get("source")
        if not isinstance(source, str):
            f.error("handbook.toml", "standard.source is missing")
            return False
        self.source = (self.dir / source).resolve()
        if not (self.source / "catalog" / "catalog.toml").is_file():
            f.error("handbook.toml", f"standard.source: no catalog/catalog.toml in {self.source}")
            return False
        self.schemas, self.registry = load_schemas(self.source)
        if not self.validate("handbook.schema.json", self.profile, "handbook.toml"):
            return False
        version = self.dir / "VERSION"
        if not version.is_file():
            f.error("VERSION", "is missing; it holds the version of the handbook release")
            return False
        self.version = version.read_text(encoding="utf-8").strip()
        if not VERSION.match(self.version):
            f.error("VERSION", f"'{self.version}' is not a version X.Y.Z")
            return False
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
            f.error("handbook.toml", f"standard.source: no VERSION in {self.source}, the catalogue's version")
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
        self._check_profile()
        self._check_kit()
        self._check_locales()
        self._check_licences()
        self._check_deviations()
        return True

    def _check_source(self):
        wanted = self.profile["standard"]["version"]
        if self.catalogue_version != wanted:
            self.findings.error(
                "handbook.toml",
                f"standard.version is {wanted}, but the catalogue in {self.source} is "
                f"{self.catalogue_version}",
            )
        if (self.source / oc_release.MANIFEST).exists():
            for problem in oc_release.verify(self.source):
                self.findings.error(self.source, problem)

    def _load_structure(self):
        """Packs, families and areas of catalog.toml."""
        f = self.findings
        self.family_pack, self.family_area = {}, {}
        for pack, info in self.catalog.get("packs", {}).items():
            for family in info.get("families", []):
                if family in self.family_pack:
                    f.error("catalog/catalog.toml", f"family {family} belongs to two packs")
                self.family_pack[family] = pack
        for area, info in self.catalog.get("areas", {}).items():
            for family in info.get("families", []):
                if family in self.family_area:
                    f.error("catalog/catalog.toml", f"family {family} belongs to two areas")
                self.family_area[family] = area
        for family in self.family_pack:
            if family not in self.family_area:
                f.error("catalog/catalog.toml", f"family {family} has no area")
        self.families = list(self.family_pack)

    def _load_rules(self, root, origin):
        f = self.findings
        if not root.is_dir():
            return
        found = {}
        for path in sorted(root.rglob("*.md")):
            match = RULE_FILE.match(path.name)
            if not match or path.parent.parent != root:
                f.error(self.rel(path), "rule files are named <family>/<ID>.<lang>.md")
                continue
            try:
                meta, sections = parse_rule_file(path)
            except ValueError as error:
                f.error(self.rel(path), str(error))
                continue
            found.setdefault(match["id"], {})[match["lang"]] = (path, meta, sections)
        for rule_id, files in found.items():
            canonical = files.pop(CANONICAL, None)
            if canonical is None:
                for path, _, _ in files.values():
                    f.error(self.rel(path), f"translation without a canonical {rule_id}.{CANONICAL}.md")
                continue
            rule = self._check_canonical(rule_id, origin, *canonical)
            if rule is None:
                continue
            for lang, (path, meta, sections) in sorted(files.items()):
                if self._check_translation(rule, path, meta, sections):
                    rule.translations[lang] = (meta, sections)

    def _check_texts(self, where, meta, sections, declared):
        for name in REQUIRED_SECTIONS:
            if name not in sections:
                self.findings.error(where, f"section '## {name}' is missing")
        texts = [meta.get("title", ""), meta.get("short", ""), *sections.values()]
        for name in sorted({n.strip() for text in texts for n in PARAM.findall(text)}):
            if name not in declared:
                self.findings.error(where, f"unknown parameter {{{{{name}}}}}; declare it in [params]")

    def _check_canonical(self, rule_id, origin, path, meta, sections):
        f, where = self.findings, self.rel(path)
        if not self.validate("rule.schema.json", meta, where):
            return None
        if meta["id"] != rule_id:
            f.error(where, f"id {meta['id']} does not match the file name")
            return None
        if rule_id in self.rules:
            f.error(where, f"{rule_id} is defined twice")
            return None
        match = RULE_ID.match(rule_id)
        family = match["family"]
        if path.parent.name != family.lower():
            f.error(where, f"belongs in the folder {family.lower()}/")
        if origin == "catalogue":
            if match["own"]:
                f.error(where, "catalogue IDs never start with X-")
            elif family not in self.family_pack:
                f.error(where, f"family {family} is not listed in catalog/catalog.toml")
            elif meta["pack"] != self.family_pack[family]:
                f.error(where, f"pack is '{meta['pack']}', but family {family} belongs to pack "
                        f"'{self.family_pack[family]}'")
        else:
            if not match["own"]:
                f.error(where, "own rules start with X- (for example X-HW-1)")
            if meta["pack"] not in self.packs:
                f.error(where, f"pack '{meta['pack']}' is not one of the adopted packs")
            elif family in self.family_pack and meta["pack"] != self.family_pack[family]:
                f.error(where, f"pack is '{meta['pack']}', but family {family} belongs to pack "
                        f"'{self.family_pack[family]}'")
        params = meta.get("params", {})
        self._check_texts(where, meta, sections, params)
        for name, spec in params.items():
            if "enum" in spec and spec["default"] not in spec["enum"]:
                f.error(where, f"default of parameter {name} is not one of its allowed values")
        if meta["status"] == "deprecated" and not meta.get("replaced_by"):
            f.error(where, "a deprecated rule names its successor in replaced_by")
        own_family = origin == "own" and family not in self.family_pack
        rule = Rule(rule_id, origin, path, meta, sections, f"X-{family}" if own_family else family)
        self.rules[rule_id] = rule
        return rule

    def _check_translation(self, rule, path, meta, sections):
        f, where = self.findings, self.rel(path)
        before = f.count("error")
        extra = sorted(set(meta) - TRANSLATION_KEYS)
        if extra:
            f.error(where, f"a translation carries only id, revision, title and short, not {', '.join(extra)}")
        if meta.get("id") != rule.id:
            f.error(where, f"id {meta.get('id')} does not match the file name")
        if meta.get("revision") != rule.revision:
            f.error(where, f"revision {meta.get('revision')} differs from revision {rule.revision} of "
                    "the canonical file; update the translation")
        for key, limit in (("title", 80), ("short", 120)):
            if key in meta and not (isinstance(meta[key], str) and 0 < len(meta[key]) <= limit):
                f.error(where, f"{key} must be a text of 1 to {limit} characters")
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
                        f"in a language other than {CANONICAL}")
                continue
            rule = self.rules.get(match["id"])
            if rule is None or rule.origin != "catalogue":
                f.error(where, f"{match['id']} is not a rule of the catalogue; translations of own rules "
                        "live next to them in rules/")
                continue
            if parts[1] != rule.family.lower():
                f.error(where, f"belongs in the folder translations/{parts[0]}/{rule.family.lower()}/")
                continue
            try:
                meta, sections = parse_rule_file(path)
            except ValueError as error:
                f.error(where, str(error))
                continue
            revision = meta.get("revision")
            if isinstance(revision, int) and revision < rule.revision:
                f.warning(where, f"revision {revision} is older than revision {rule.revision} of the "
                          "catalogue rule; the build skips it and falls back, in the end to English")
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
                f.error(self.rel(folder), "the kit holds one folder per component with a component.toml")
                continue
            meta = read_toml(folder / "component.toml", f, where)
            if meta is None or not self.validate("component.schema.json", meta, where):
                continue
            cid, own = meta["id"], meta["id"].startswith("x-")
            if cid != folder.name:
                f.error(where, f"id {cid} does not match the folder name")
                continue
            if origin == "catalogue" and (own or meta["kind"].startswith("x-")):
                f.error(where, "catalogue components and their kinds never start with x-")
            if origin == "own":
                if not own:
                    f.error(where, "own components start with x- (for example x-device-register)")
                if meta["pack"] not in self.packs:
                    f.error(where, f"pack '{meta['pack']}' is not one of the adopted packs")
            elif meta["pack"] not in self.catalog.get("packs", {}):
                f.error(where, f"pack '{meta['pack']}' is not in the catalogue")
            sources = {target["source"] for target in meta["targets"] if "source" in target}
            if origin == "catalogue" and "replaces" in meta:
                f.error(where, "only own components replace a catalogue component")
            for key in ("templated", "executable"):
                for source in meta.get(key, []):
                    if source not in sources:
                        f.error(where, f"{key}: {source} is not the source of a target")
            for source in sorted(sources):
                path = folder / source
                if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()):
                    f.error(where, f"source {source} is not a file of the component")
            for name, spec in meta.get("options", {}).items():
                if "enum" in spec and spec["default"] not in spec["enum"]:
                    f.error(where, f"default of option {name} is not one of its allowed values")
            self.components[cid] = Component(origin, folder, meta)

    def _assign_areas(self):
        own_areas = {}
        for family, value in self.profile.get("areas", {}).items():
            key, titles = (value, {}) if isinstance(value, str) else (value["key"], value["title"])
            own_areas[family] = key
            if titles and key in self.catalog.get("areas", {}):
                self.findings.warning("handbook.toml", f"areas.{family}: the area '{key}' takes its "
                                      "title from the catalogue")
            elif titles:
                self.own_area_titles.setdefault(key, titles)
        self.own_areas = own_areas
        for rule in self.rules.values():
            if rule.family in self.family_area:
                rule.area = self.family_area[rule.family]
            else:
                rule.area = own_areas.get(rule.family, "own")

    def _check_profile(self):
        f = self.findings
        for pack in self.packs:
            if pack not in self.catalog.get("packs", {}):
                f.error("handbook.toml", f"pack '{pack}' is not in the catalogue")
        declared, first = {}, {}
        self.rule_params = {name for rule in self.rules.values() for name in rule.meta.get("params", {})}
        for rule in self.rules.values():
            for name, spec in rule.meta.get("params", {}).items():
                if name not in declared:
                    declared[name], first[name] = spec, rule.id
                elif any(spec.get(key) != declared[name].get(key) for key in ("default", "enum")):
                    f.error(self.rel(rule.path), f"parameter {name} is declared differently by "
                            f"{first[name]}; parameters share one namespace, so use another name")
        for component in self.components.values():
            for name, spec in component.meta.get("options", {}).items():
                if name not in declared:
                    declared[name], first[name] = spec, component.id
                elif any(spec.get(key) != declared[name].get(key) for key in ("default", "enum")):
                    f.error(self.rel(component.folder / "component.toml"), f"option {name} is declared "
                            f"differently by {first[name]}; options share one namespace with parameters, "
                            "so use another name")
        self.declared = declared
        for name, value in self.profile.get("params", {}).items():
            if name not in declared:
                f.error("handbook.toml", f"params.{name}: no rule or kit component declares this parameter")
            elif "enum" in declared[name] and value not in declared[name]["enum"]:
                allowed = ", ".join(map(str, declared[name]["enum"]))
                f.error("handbook.toml", f"params.{name}: '{value}' is not one of {allowed}")
        own_families = {rule.family for rule in self.rules.values() if rule.origin == "own"}
        for family, area in self.own_areas.items():
            if area in RESERVED_AREAS:
                f.error("handbook.toml", f"areas.{family}: '{area}' is reserved for a generated file")
            if family not in own_families:
                f.warning("handbook.toml", f"areas.{family}: no own rule belongs to this family")
        for amend in self.profile.get("amend", []):
            rule = self.handbook_rule(amend["rule"], f"handbook.toml: amend {amend['rule']}")
            if rule and not rule.meta.get("extensible"):
                f.error(f"handbook.toml: amend {rule.id}", "the rule is not extensible; text that "
                        "changes it is a deviation")

    def _check_kit(self):
        """Parameters, implemented and replaced components, licences and target paths of the kit."""
        f = self.findings
        replacing = {}
        for component in self.components.values():
            where = self.rel(component.folder / "component.toml")
            allowed = self.rule_params | set(component.meta.get("options", {}))
            texts = [target["path"] for target in component.meta["targets"]]
            for source in component.meta.get("templated", []):
                for path in [component.folder / source, *component.variants(source).values()]:
                    try:
                        texts.append(path.read_text(encoding="utf-8"))
                    except (OSError, UnicodeDecodeError):
                        f.error(where, f"templated file {self.rel(path)} is not UTF-8 text")
            for name in sorted({n for text in texts for n in PARAM.findall(text)} - allowed):
                if name in self.declared:
                    f.error(where, f"{{{{{name}}}}} is an option of another component; a component uses "
                            "only parameters of rules and its own options")
                else:
                    f.error(where, f"unknown parameter {{{{{name}}}}}; declare it under [options]")
            for rule_id in component.meta.get("implements", []):
                if rule_id not in self.rules:
                    f.error(where, f"implements {rule_id}, which is not a rule of the catalogue or of the profile")
            replaced = component.meta.get("replaces")
            if replaced and component.origin == "own":
                other = self.components.get(replaced)
                if other is None or other.origin != "catalogue":
                    f.error(where, f"replaces {replaced}, which is not a component of the catalogue")
                elif other.meta["pack"] not in self.packs:
                    f.error(where, f"replaces {replaced}, which is not part of this handbook: its pack "
                            f"'{other.meta['pack']}' is not adopted")
                elif replaced in replacing:
                    f.error(where, f"replaces {replaced}, which {replacing[replaced]} replaces already")
                else:
                    replacing[replaced] = component.id
                    mine = sorted(str(path) for _, path in self.targets(component))
                    theirs = sorted(str(path) for _, path in self.targets(other))
                    if mine != theirs:
                        f.error(where, f"replaces {replaced}, so it delivers the same targets: "
                                + ", ".join(map(str, theirs)))
                    else:
                        f.note(where, f"replaces the catalogue component {replaced}")
        paths, generated = {}, self.generated_paths()
        base = self.handbook_dir().rstrip("/")
        for component in self.kit_components():
            where = self.rel(component.folder / "component.toml")
            allowed = self.rule_params | set(component.meta.get("options", {}))
            for (_, path), target in zip(self.targets(component), component.meta["targets"]):
                if set(PARAM.findall(target["path"])) - allowed:
                    continue  # reported above
                if "release" in target and target["release"] not in generated:
                    f.error(where, f"release {target['release']} is not a file the build writes for this "
                            "handbook, such as agents/handbook.md")
                if path is None:
                    f.error(where, f"target {target['path']} becomes {self.fill(target['path'])}, which "
                            "leaves the repository")
                elif reserved_target(path, base):
                    f.error(where, f"target {path} lies in .git/ or in the handbook folder {base}/")
                elif path in paths:
                    f.error(where, f"target {path} is also a target of {paths[path]}")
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
                f.error(where, "own labels are named locales/<lang>.toml with a BCP 47 language tag")
                continue
            labels = read_toml(path, f, where)
            for key, value in (labels or {}).items():
                if key not in base:
                    f.warning(where, f"{key}: not a label of the catalogue; it is never used")
                elif not isinstance(value, str):
                    f.error(where, f"{key}: a label is a text")
                elif not placeholders(value) <= placeholders(base[key]):
                    unknown = ", ".join(sorted(placeholders(value) - placeholders(base[key])))
                    f.error(where, f"{key}: unknown placeholder {unknown}")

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
                    "licence text of the catalogue")
        licence = self.profile["organisation"]["licence"]
        if not self.licence_text(licence, own=True):
            f.error("handbook.toml", f"organisation.licence: LICENSES/{licence}.txt is missing")
        for component in self.components.values():
            where, licence = self.rel(component.folder / "component.toml"), component.meta.get("licence")
            if not component.sources():
                if licence:
                    f.error(where, "licence: the component has no files of its own; the release files it "
                            "links carry the release's licence, so leave licence out")
            elif not licence:
                f.error(where, "licence: a component with files of its own names their licence")
            elif component in self.kit_components() and not self.licence_text(licence, own=component.origin == "own"):
                f.error(where, f"licence: LICENSES/{licence}.txt is missing")

    def _check_deviations(self):
        f = self.findings
        months = self.profile.get("settings", {}).get("exception_max_months", 12)
        for entry in self.deviations.get("explanation", []):
            where = f"exceptions.toml: explanation {entry['rule']}"
            rule = self.handbook_rule(entry["rule"], where)
            if rule and rule.level != "SHOULD":
                hint = "; a MUST rule needs an exception" if rule.level == "MUST" else ""
                f.error(where, f"{rule.id} is a {rule.level} rule, explanations are for SHOULD rules{hint}")
            if not is_sentence(entry["reason"]):
                f.error(where, "the reason must be at least one full sentence")
        for index, entry in enumerate(self.deviations.get("exception", [])):
            where = f"exceptions.toml: exception {entry['rule']}"
            rule = self.handbook_rule(entry["rule"], where)
            if rule and rule.level != "MUST":
                f.error(where, f"{rule.id} is a {rule.level} rule, exceptions are for MUST rules"
                        + ("; a SHOULD rule needs an explanation" if rule.level == "SHOULD" else ""))
            granted, expires = as_date(entry["granted"]), as_date(entry["expires"])
            limit = add_months(granted, months)
            if expires <= granted:
                f.error(where, "expires must be later than granted")
            elif expires > limit:
                f.error(where, f"expires {expires} is later than granted plus {months} months ({limit})")
            if rule and entry["revision"] > rule.revision:
                f.error(where, f"revision {entry['revision']} does not exist; the rule is at "
                        f"revision {rule.revision}")
            elif rule and entry["revision"] < rule.revision:
                f.warning(where, f"no longer counts: granted for revision {entry['revision']}, the "
                          f"rule is at revision {rule.revision}", code=f"outdated:{index}")
            if not is_sentence(entry["reason"]):
                f.error(where, "the reason must be at least one full sentence")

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
            used, meta, sections = CANONICAL, rule.meta, rule.sections
            for candidate in candidates(lang):
                found = rule.own_translations.get(candidate) or rule.translations.get(candidate)
                if found:
                    translated, sections = found
                    used, meta = candidate, {**rule.meta, **translated}
                    break
                if candidate == CANONICAL:
                    break
            if used != lang:
                self.findings.note(self.rel(rule.path), f"no '{lang}' translation, using '{used}'")
            values = self.param_values(rule)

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
        titles = self.catalog.get("areas", {}).get(area, {}).get("title") or self.own_area_titles.get(area, {})
        for lang in candidates(self.profile["standard"]["language"]):
            if lang in titles:
                return titles[lang]
        return self.text("own_area") if area == "own" else area.replace("-", " ").capitalize()

    def scope_text(self, scope):
        return self.text("scope_all") if scope == "*" else ", ".join(f"`{s}`" for s in scope)

    def document(self, blocks):
        header = self.text(
            "managed",
            organisation=self.organisation,
            release=self.release["name"],
            version=self.release["version"],
        )
        text = "\n\n".join([f"<!-- {header} -->", *blocks])
        text = "\n".join(line.rstrip() for line in text.split("\n"))
        return re.sub(r"\n{3,}", "\n\n", text).strip("\n") + "\n"

    def render_rule(self, rule, depth, why):
        _, title, short, sections = self.localised(rule)
        t, mark = self.text, "#" * depth
        blocks = [f"{mark} {rule.id} ({rule.level}): {title}", f"**{t('short')}:** {short}"]
        applies = rule.meta["applies_to"]
        limits = [values for values in (applies["kind"], applies["visibility"]) if values != ["all"]]
        if limits:
            blocks.append(f"**{t('applies_to')}:** " + "; ".join(", ".join(v) for v in limits))
        if rule.meta["status"] == "deprecated":
            blocks.append("*" + t("deprecated", replaced_by=", ".join(rule.meta["replaced_by"])) + "*")
        for name in SECTIONS:
            if name not in sections or (name == "Why" and not why):
                continue
            blocks += [f"{mark}# {t(name.lower())}", shift_headings(sections[name], depth - 1)]
            if name == "Rule":
                for amend in self.profile.get("amend", []):
                    if amend["rule"] == rule.id:
                        label = t("amendment", organisation=self.organisation)
                        blocks.append(f"**{label}:** {amend['text'].strip()}")
        return blocks

    def render_handbook(self, rules):
        t, base = self.text, self.handbook_dir()
        blocks = [
            f"# {t('handbook', organisation=self.organisation)}",
            t("handbook_intro", deviations=f"{base}docs/deviations.md"),
        ]
        core = [rule for rule in rules if rule.meta.get("core")]
        if core:
            blocks.append(f"## {t('core_rules')}")
            for rule in core:
                blocks += self.render_rule(rule, 3, why=False)
        others = [rule for rule in rules if not rule.meta.get("core")]
        if others:
            blocks.append(f"## {t('other_rules')}")
        for area in self.area_keys(others):
            lines = [
                f"- **{rule.id}** ({rule.level}): {self.localised(rule)[2]}"
                for rule in others
                if rule.area == area
            ]
            blocks += [
                f"### {self.area_title(area)}",
                t("full_text", path=f"{base}agents/{area}.md"),
                "\n".join(lines),
            ]
        return self.document(blocks)

    def render_deviations(self):
        t = self.text
        blocks = [f"# {t('deviations', organisation=self.organisation)}", t("deviations_intro")]
        order = {rule.id: i for i, rule in enumerate(self.handbook_rules())}

        def entries(kind):
            items = self.deviations.get(kind, [])
            return sorted(items, key=lambda e: order.get(e["rule"], len(order)))

        blocks.append(f"## {t('exceptions')}")
        exceptions = entries("exception")
        for entry in exceptions:
            rule = self.rules[entry["rule"]]
            lines = [
                f"- {t('scope')}: {self.scope_text(entry['scope'])}",
                f"- {t('reason')}: {entry['reason']}",
                f"- {t('risk')}: {entry['risk']}",
                f"- {t('mitigation')}: {entry['mitigation']}",
                f"- {t('approver')}: {entry['approver']}",
                f"- {t('granted')}: {entry['granted']}",
                f"- {t('expires')}: {entry['expires']}",
            ]
            if "target" in entry:
                lines.append(f"- {t('target')}: {entry['target']}")
            lines.append(f"- {t('revision')}: {entry['revision']}")
            if entry["revision"] < rule.revision:
                text = t("no_longer_counts", granted=entry["revision"], current=rule.revision)
                lines.append(f"- **{text}**")
            blocks += [f"### {rule.id}: {self.localised(rule)[1]}", "\n".join(lines)]
        if not exceptions:
            blocks.append(t("none"))
        blocks.append(f"## {t('explanations')}")
        explanations = entries("explanation")
        for entry in explanations:
            rule = self.rules[entry["rule"]]
            lines = [
                f"- {t('scope')}: {self.scope_text(entry['scope'])}",
                f"- {t('reason')}: {entry['reason']}",
            ]
            blocks += [f"### {rule.id}: {self.localised(rule)[1]}", "\n".join(lines)]
        if not explanations:
            blocks.append(t("none"))
        return self.document(blocks)

    def render_rules_json(self, rules):
        entries = []
        for rule in rules:
            lang, title, short, _ = self.localised(rule)
            deviations = [{"type": "explanation", **e} for e in self.explanations_for(rule.id)]
            for entry in self.exceptions_for(rule.id):
                current = entry["revision"] == rule.revision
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
                "core": bool(rule.meta.get("core")),
                "extensible": bool(rule.meta.get("extensible")),
                "applies_to": rule.meta["applies_to"],
                "title": title,
                "short": short,
                "language": lang,
                "params": self.param_values(rule),
                "amendments": [a["text"] for a in self.profile.get("amend", []) if a["rule"] == rule.id],
                "deviations": deviations,
            })
        data = {
            "organisation": self.organisation,
            "release": {"name": self.release["name"], "version": self.release["version"]},
            "standard": {"name": STANDARD, "version": self.catalogue_version},
            "language": self.profile["standard"]["language"],
            "packs": self.packs,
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
        for component in self.kit_components():
            if not component.sources():
                continue
            own, spdx = component.origin == "own", component.meta["licence"]
            texts.setdefault(spdx, self.licence_text(spdx, own=own))
            holders = tuple(self.copyright) if own else (
                f"Open Conventions contributors: catalogue {STANDARD} {self.catalogue_version}, {STANDARD_URL}",)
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
            for folder, why in (("agents", False), ("docs", True)):
                blocks = [f"# {self.area_title(area)}"]
                for rule in in_area:
                    blocks += self.render_rule(rule, 2, why)
                files[f"{folder}/{area}.md"] = self.document(blocks)
        files["docs/deviations.md"] = self.render_deviations()
        files["rules.json"] = self.render_rules_json(rules)
        files.update(self.render_kit())
        files.update(self.render_licences())
        return dict(sorted(files.items()))

    def write(self, folder):
        """Writes the release into an empty folder, with manifest.json and SHA256SUMS."""
        for rel, content in self.render().items():
            path = folder / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8")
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


# Auditing


def parse_deviations(text, headings):
    """Items '- ID: reason' under a deviations heading of AGENTS.md: ([line, id, reason], problems)."""
    items, problems, inside, level = [], [], False, 0
    for number, (line, in_fence) in enumerate(fenced(text.split("\n")), 1):
        heading = HEADING.match(line) if not in_fence else None
        if heading:
            if inside and len(heading[1]) <= level:
                inside = False
            if heading[2].strip().casefold() in headings:
                inside, level = True, len(heading[1])
            continue
        if not inside or in_fence or not line.strip():
            continue
        item = ITEM.match(line)
        if item:
            items.append([number, item["id"], item["reason"].strip()])
        elif line[:1] in (" ", "\t") and items:
            items[-1][2] = f"{items[-1][2]} {line.strip()}"
        else:
            problems.append((number, f"not a deviation item '- ID: reason': {line.strip()}"))
    return items, problems


def in_scope(scope, name):
    return scope == "*" or any(fnmatch.fnmatchcase(name, pattern) for pattern in scope)


def audit(hb, repos, today):
    """Adds the audit findings to hb.findings and returns the conformance report as a dict."""
    f = hb.findings
    exceptions, explanations = [], []
    for index, entry in enumerate(hb.deviations.get("exception", [])):
        rule, where = hb.rules.get(entry["rule"]), f"exceptions.toml: exception {entry['rule']}"
        status = "valid"
        if rule and entry["revision"] < rule.revision:
            status = "outdated revision"
            f.items = [item for item in f.items if item.code != f"outdated:{index}"]
            f.error(where, f"granted for revision {entry['revision']}, the rule is at revision "
                    f"{rule.revision}: review it and record the new revision")
        if as_date(entry["expires"]) < today:
            status = "expired"
            f.error(where, f"expired on {entry['expires']}")
        elif as_date(entry["granted"]) > today:
            status = "not yet granted"
            f.warning(where, f"counts only from {entry['granted']}")
        exceptions.append({**entry, "status": status})
    for entry in hb.deviations.get("explanation", []):
        explanations.append(dict(entry))

    report_repos = []
    headings = {REPOSITORY_HEADING.casefold(), hb.text("repository_deviations").casefold()}
    for repo_dir in repos:
        repo = Path(repo_dir).resolve()
        declaration = read_declaration(repo, hb.schemas, hb.registry, f, repo.name)
        name = declaration["name"] if declaration else repo.name
        report_repos.append(audit_repository(hb, repo, name, declaration, headings, exceptions,
                                             explanations))

    if repos:
        names = [entry["name"] for entry in report_repos]
        for kind, items in (("exception", exceptions), ("explanation", explanations)):
            for entry in items:
                if not any(in_scope(entry["scope"], name) for name in names):
                    f.warning(f"exceptions.toml: {kind} {entry['rule']}",
                              "matches none of the audited repositories")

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
        "findings": [item._asdict() for item in f.items if item.level != "note"],
        "summary": {"errors": f.count("error"), "warnings": f.count("warning")},
    }


def read_declaration(repo, schemas, registry, findings, where, missing=None):
    """repository.toml of a repository if it is valid; reports a missing or invalid one.

    A missing declaration is a warning in the audit, which falls back to the folder name; missing
    is the error message for commands that cannot do without it.
    """
    path = repo / REPOSITORY_FILE
    if not path.is_file():
        if missing:
            findings.error(where, missing)
        else:
            findings.warning(where, f"has no {REPOSITORY_FILE}; the audit uses the folder name and "
                             "counts every rule and kit component as applying")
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


def missing_licences(repo, release):
    """Licence texts of a vendored release that the repository's LICENSES/ lacks (REUSE reads only there).

    Anything at the path, also a link, counts as present and is never replaced.
    """
    return [path for path in sorted((release / "LICENSES").glob("*.txt"))
            if not ((repo / "LICENSES" / path.name).exists() or (repo / "LICENSES" / path.name).is_symlink())]


def licence_ids(repo, skip):
    """SPDX identifiers the repository names: in its REUSE.toml files, .license files and file headers."""
    # REUSE-IgnoreStart
    found, header = set(), re.compile(r"SPDX-License-Identifier\s*[:=]\s*\"?([^\"\n]+)")
    # REUSE-IgnoreEnd
    for root, folders, files in os.walk(repo):
        folders[:] = [d for d in folders if d not in (".git", "node_modules", "LICENSES")
                      and not (Path(root) / d).resolve() == skip]
        for name in files:
            try:
                with open(Path(root) / name, "rb") as handle:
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


def audit_licences(f, repo, name, base):
    """Licence texts and root REUSE.toml of a repository with a vendored release (spec/releases.md)."""
    release = repo / base
    for text in missing_licences(repo, release):
        f.warning(f"{name}/LICENSES/{text.name}", f"is missing: REUSE reads licence texts only from the "
                  f"repository's LICENSES/, so copy it from {base}LICENSES/ (handbook.py apply does)")
    shipped = {path.stem for path in (release / "LICENSES").glob("*.txt")}
    present = sorted(path for path in (repo / "LICENSES").glob("*.txt") if path.stem not in shipped)
    if present:
        used = licence_ids(repo, release.resolve())
        for path in present:
            if path.stem not in used:
                f.warning(f"{name}/LICENSES/{path.name}", "is not a licence of the vendored release and nothing "
                          "else in the repository names it, so reuse lint reports it as unused; remove it "
                          "if a licence change of the handbook left it behind")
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
            f.warning(f"{name}/REUSE.toml", f"an annotation with precedence '{precedence}' covers {base}; "
                      "the vendored release's own REUSE.toml then no longer decides alone, so leave the "
                      "folder out or use 'closest'")


def audit_repository(hb, repo, name, declaration, headings, exceptions, explanations):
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
        "exceptions": [e["rule"] for e in exceptions if in_scope(e["scope"], name) and e["rule"] not in outside],
        "kit": [],
    }
    agents, items = repo / "AGENTS.md", []
    if agents.is_file():
        items, problems = parse_deviations(agents.read_text(encoding="utf-8"), headings)
        for number, message in problems:
            f.warning(f"{name}/AGENTS.md:{number}", message)
    else:
        f.warning(name, "has no AGENTS.md")
    for number, rule_id, reason in items:
        where = f"{name}/AGENTS.md:{number}"
        rule = hb.rules.get(rule_id)
        entry = {"rule": rule_id, "level": rule.level if rule else None, "reason": reason}
        if rule is None or not hb.in_handbook(rule):
            f.error(where, f"{rule_id} is not a rule of the handbook")
            entry["status"] = "unknown rule"
        elif rule_id in outside:
            f.warning(where, f"{rule_id} does not apply to this repository ({', '.join(declaration['kind'])}, "
                      f"{declaration['visibility']}); it needs no deviation")
            entry["status"] = "does not apply"
        elif rule.level == "MUST":
            covering = [
                e for e in exceptions
                if e["rule"] == rule_id and in_scope(e["scope"], name) and e["status"] == "valid"
            ]
            if covering:
                entry["status"] = f"exception until {covering[0]['expires']}"
            else:
                f.error(where, f"{rule_id} is a MUST rule; deviating needs a valid exception for "
                        f"{name} in the handbook's exceptions.toml")
                entry["status"] = "no valid exception"
        elif rule.level == "MAY":
            f.warning(where, f"{rule_id} is a MAY rule; deviating from it needs no explanation")
            entry["status"] = "not needed"
        else:
            entry["status"] = "explained"
        if not is_sentence(reason):
            f.error(where, f"the reason for {rule_id} must be at least one full sentence")
            entry["status"] = "reason too short"
        result["deviations"].append(entry)

    base = hb.handbook_dir()
    if declaration and declaration.get("handbook_dir", DEFAULT_HANDBOOK_DIR) != base:
        declared = declaration.get("handbook_dir", DEFAULT_HANDBOOK_DIR)
        default = "" if "handbook_dir" in declaration else " (the default)"
        f.error(f"{name}/{REPOSITORY_FILE}", f"handbook_dir is {declared}{default}, but the handbook's is "
                f"{base}; the generated files name the handbook's folder, so both must match")
        base = declared
    explained = "AGT-3" in {item[1] for item in items} or "AGT-3" in result["explanations"] or "AGT-3" in outside
    manifest = repo / base / oc_release.MANIFEST
    if not manifest.is_file():
        if not explained:
            f.error(name, f"pins no handbook release: {base}{oc_release.MANIFEST} is missing")
        return result
    problems = oc_release.verify(repo / base)
    for problem in problems:
        f.error(f"{name}/{base}", problem)
    audit_kit(hb, repo, name, declaration, base, result)
    audit_licences(f, repo, name, base)
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return result
    if not hb.validate("manifest.schema.json", data, f"{name}/{base}{oc_release.MANIFEST}"):
        return result
    result["handbook"] = {"name": data.get("name"), "version": data.get("version"), "verified": not problems}
    if data.get("name") != hb.release["name"]:
        f.error(name, f"pins {data.get('name')}, not {hb.release['name']}")
    elif data.get("version") != hb.release["version"]:
        f.warning(name, f"pins version {data.get('version')}, the profile is at {hb.release['version']}")
    return result


def audit_kit(hb, repo, name, declaration, base, result):
    """Checks the links of the reference components that apply to the repository."""
    f = hb.findings
    deselected = set((declaration or {}).get("kit", {}).get("deselect", []))
    components = hb.kit_components()
    for cid in sorted(deselected - {c.id for c in components}):
        f.warning(f"{name}/{REPOSITORY_FILE}", f"kit.deselect: {cid} is not a component of the handbook")
    for component in components:
        if component.id in deselected or not applies(component.meta["applies_to"], declaration):
            continue
        if component.delivery != "reference":
            continue
        for source, path in hb.targets(component):
            problem = target_problem(repo, path, base)
            if path is None or problem:
                if path is not None:
                    f.error(f"{name}/{path}", f"the target of the kit component {component.id} {problem}")
                continue
            state = link_state(repo / path, repo / base / source)
            result["kit"].append({"component": component.id, "path": path, "status": state})
            where = f"{name}/{path}"
            if state == "missing":
                f.warning(where, f"the link to the kit component {component.id} is missing; run handbook.py apply")
            elif state == "broken":
                f.error(where, f"the link to the kit component {component.id} is broken: {base}{source} "
                        "is missing")
            elif state != "ok":
                f.warning(where, f"{state} to {base}{source}; link it with handbook.py apply, or deselect "
                          f"{component.id} in {REPOSITORY_FILE}")


def apply(repo, check, out):
    """Links reference components and copies scaffold components into a repository; returns problems."""
    repo, findings = Path(repo).resolve(), Findings()
    schemas, registry = load_schemas(TOOL_ROOT)
    declaration = read_declaration(repo, schemas, registry, findings, repo.name,
                                   missing=f"has no {REPOSITORY_FILE}; declare the repository first "
                                   "(spec/profiles.md, repository declaration)")
    base = (declaration or {}).get("handbook_dir", DEFAULT_HANDBOOK_DIR)
    release = repo / base
    if declaration is not None:
        for problem in oc_release.verify(release):
            findings.error(f"{repo.name}/{base}", problem)
    if findings.count("error"):
        findings.print(out)
        return findings.count("error")
    try:
        kit = json.loads((release / KIT_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kit = None
    if kit is None or not validate(schemas, registry, "kit.schema.json", kit, f"{repo.name}/{base}{KIT_FILE}",
                                   findings):
        if kit is None:
            findings.error(f"{repo.name}/{base}", f"the release has no readable {KIT_FILE}")
        findings.print(out)
        return 1
    if kit["handbook_dir"] != base:
        findings.error(f"{repo.name}/{REPOSITORY_FILE}", f"handbook_dir is {base}, but the release was built for "
                       f"{kit['handbook_dir']}; the generated files name that folder, so both must match")
        findings.print(out)
        return 1
    deselected = set(declaration.get("kit", {}).get("deselect", []))
    for cid in sorted(deselected - {c["id"] for c in kit["components"]}):
        findings.warning(f"{repo.name}/{REPOSITORY_FILE}", f"kit.deselect: {cid} is not a component of the release")
    problems, done = 0, {"linked": 0, "copied": 0, "licences": 0}

    def problem(path, message):
        nonlocal problems
        problems += 1
        print(f"problem: {path}: {message}", file=out)

    for component in kit["components"]:
        cid = component["id"]
        if cid in deselected or not applies(component["applies_to"], declaration):
            print(f"skipped: {cid} ({'deselected' if cid in deselected else 'does not apply'})", file=out)
            continue
        for target in component["targets"]:
            path, vendored = safe_path(target["path"]), release / target["source"]
            unsafe = target_problem(repo, path, base)
            if unsafe or safe_path(target["source"]) is None or not vendored.is_file():
                problem(target["path"], unsafe or f"its source {target['source']} is not part of the release")
                continue
            dest = repo / path
            try:
                if component["delivery"] == "reference":
                    link = os.path.relpath(vendored, dest.parent.resolve())
                    state = link_state(dest, vendored)
                    if state == "ok":
                        print(f"ok: {path} -> {link}", file=out)
                    elif state == "missing" and not check:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.symlink_to(link)
                        done["linked"] += 1
                        print(f"linked: {path} -> {link}", file=out)
                    else:
                        hint = "" if state == "missing" else f"; kept, remove it or deselect {cid}"
                        problem(path, f"{state} -> {link}{hint}")
                elif dest.exists() or dest.is_symlink():
                    print(f"kept: {path} (scaffold of {cid}, owned by the repository)", file=out)
                elif check:
                    print(f"would copy: {path} (scaffold of {cid})", file=out)
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    create_file(dest, vendored.read_bytes())
                    dest.chmod(vendored.stat().st_mode & 0o777)
                    done["copied"] += 1
                    print(f"copied: {path} (scaffold of {cid})", file=out)
            except OSError as error:
                problem(path, f"cannot be written: {error.strerror or error}")
    unsafe = licences_problem(repo)
    for text in missing_licences(repo, release) if not unsafe else []:
        rel = f"LICENSES/{text.name}"
        if check:
            print(f"would copy: {rel} (licence text of the handbook release)", file=out)
            continue
        try:
            (repo / "LICENSES").mkdir(exist_ok=True)
            create_file(repo / rel, text.read_bytes())
            done["licences"] += 1
            print(f"copied: {rel} (licence text of the handbook release)", file=out)
        except OSError as error:
            problem(rel, f"cannot be written: {error.strerror or error}")
    if unsafe:
        problem("LICENSES", f"{unsafe}; no licence texts copied")
    findings.print(out)
    mode = "apply --check" if check else "apply"
    print(f"{mode}: {repo.name}: {done['linked']} linked, {done['copied']} copied, {done['licences']} "
          f"licence text(s), {problems} problem(s)", file=out)
    return problems


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def scope_cell(scope):
    return "*" if scope == "*" else ", ".join(scope)


def render_report(report):
    s = report["summary"]
    blocks = [
        f"# Conformance report: {report['organisation']}",
        "\n".join([
            f"- Handbook: {report['release']['name']} {report['release']['version']}",
            f"- Catalogue: {report['standard']['name']} {report['standard']['version']}",
            f"- Packs: {', '.join(report['packs'])}",
            f"- Date: {report['date']}",
            f"- Result: {s['errors']} error(s), {s['warnings']} warning(s)",
        ]),
        "## Findings",
        table(["Level", "Where", "Finding"], [[i["level"], i["where"], i["message"]] for i in report["findings"]])
        if report["findings"] else "None.",
        "## Exceptions",
        table(
            ["Rule", "Revision", "Scope", "Granted", "Expires", "Status", "Reason"],
            [[e["rule"], e["revision"], scope_cell(e["scope"]), e["granted"], e["expires"], e["status"],
              e["reason"]] for e in report["exceptions"]],
        ) if report["exceptions"] else "None.",
        "## Explanations",
        table(["Rule", "Scope", "Reason"],
              [[e["rule"], scope_cell(e["scope"]), e["reason"]] for e in report["explanations"]])
        if report["explanations"] else "None.",
        "## Kit",
        table(["Component", "Kind", "Delivery", "Licence", "Implements", "Replaces"],
              [[c["id"], c["kind"], c["delivery"], c["licence"] or "release", ", ".join(c["implements"]) or "-",
                c["replaces"] or "-"] for c in report["components"]]) if report["components"] else "None.",
    ]
    if report["repositories"]:
        blocks.append("## Repositories")
    for repo in report["repositories"]:
        pinned = repo["handbook"]
        pin = "none" if pinned is None else (
            f"{pinned['name']} {pinned['version']} ({'verified' if pinned['verified'] else 'does not verify'})"
        )
        blocks += [
            f"### {repo['name']}",
            "\n".join([
                "- Declaration: " + (f"{', '.join(repo['kind'])}, {repo['visibility']}" if repo["kind"]
                                     else f"none, no {REPOSITORY_FILE}"),
                f"- Handbook release: {pin}",
                f"- Rules that do not apply: {', '.join(repo['rules_not_applying']) or 'none'}",
                f"- Organisation explanations: {', '.join(repo['explanations']) or 'none'}",
                f"- Organisation exceptions: {', '.join(repo['exceptions']) or 'none'}",
                "- Kit links: " + (", ".join(f"`{k['path']}` {k['status']}" for k in repo["kit"]) or "none"),
            ]),
            table(["Rule", "Level", "Status", "Reason"],
                  [[d["rule"], d["level"] or "?", d["status"], d["reason"]] for d in repo["deviations"]])
            if repo["deviations"] else "No deviations listed in AGENTS.md.",
        ]
    return "\n\n".join(blocks) + "\n"


# Command line


def compare(expected, actual):
    """Differences between two release folders, byte for byte."""
    def listing(root):
        return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()} if root.is_dir() else {}

    want, have = listing(expected), listing(actual)
    problems = [f"{rel}: missing" for rel in sorted(set(want) - set(have))]
    problems += [f"{rel}: not part of the build" for rel in sorted(set(have) - set(want))]
    problems += [
        f"{rel}: differs" for rel in sorted(set(want) & set(have))
        if want[rel].read_bytes() != have[rel].read_bytes()
    ]
    return problems


def command_build(hb, out, check):
    if check:
        with tempfile.TemporaryDirectory() as tmp:
            hb.write(Path(tmp))
            hb.findings.print(sys.stderr)
            problems = compare(Path(tmp), out)
        for problem in problems:
            print(f"{out}/{problem}", file=sys.stderr)
        print(f"build --check: {out}: {'up to date' if not problems else 'out of date, rebuild it'}")
        return 1 if problems else 0
    out = Path(os.path.abspath(out))
    problem = oc_release.replace_problem(out, hb.release["name"])
    if problem:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{out.name}-", dir=out.parent))
    try:
        tmp.chmod(0o755)
        hb.write(tmp)
        if out.exists():
            shutil.rmtree(out)
        tmp.rename(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    hb.findings.print(sys.stderr)
    print(f"build: {out}: {len(hb.handbook_rules())} rules, {len(hb.kit_components())} kit components")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="handbook.py", description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="validate a profile and its catalogue")
    check.add_argument("profile", type=Path, help="folder with handbook.toml")
    build = commands.add_parser("build", help="build the handbook release")
    build.add_argument("profile", type=Path, help="folder with handbook.toml")
    build.add_argument("--out", type=Path, help="release folder (default: dist/ next to handbook.toml)")
    build.add_argument("--check", action="store_true", help="compare a fresh build with --out")
    audit_parser = commands.add_parser("audit", help="list deviations and audit repositories")
    audit_parser.add_argument("profile", type=Path, help="folder with handbook.toml")
    audit_parser.add_argument("repos", type=Path, nargs="*", help="repository folders to audit")
    audit_parser.add_argument("--json", type=Path, metavar="FILE", help="also write the report as JSON")
    audit_parser.add_argument("--today", type=datetime.date.fromisoformat, default=datetime.date.today(),
                              help="date to check expiry against (default: today)")
    apply_parser = commands.add_parser("apply", help="link and copy the kit components into a repository")
    apply_parser.add_argument("repo", type=Path, help="repository folder with repository.toml")
    apply_parser.add_argument("--check", action="store_true", help="report missing or wrong links only")
    args = parser.parse_args(argv)

    if args.command == "apply":
        return 1 if apply(args.repo, args.check, sys.stdout) else 0

    hb = Handbook(args.profile)
    errors = hb.findings.count("error")
    # The audit reports check errors along with its own findings, as long as the profile loaded.
    if args.command == "check" or (errors and (args.command == "build" or not hb.loaded)):
        hb.findings.print(sys.stdout if args.command == "check" else sys.stderr)
        rules = len(hb.handbook_rules()) if hb.loaded else 0
        components = len(hb.kit_components()) if hb.loaded else 0
        print(f"check: {args.profile}: {errors} error(s), {hb.findings.count('warning')} warning(s), "
              f"{rules} rules and {components} kit components in the handbook")
        return 1 if errors else 0
    if args.command == "build":
        return command_build(hb, args.out or hb.dir / "dist", args.check)
    hb.text = hb.locale(Findings())
    report = audit(hb, args.repos, args.today)
    sys.stdout.write(render_report(report))
    if args.json:
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"audit: {report['summary']['errors']} error(s), {report['summary']['warnings']} warning(s)",
          file=sys.stderr)
    return 1 if report["summary"]["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
