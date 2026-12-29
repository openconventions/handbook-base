# 🧰 The reference tool: handbook.py

`tools/handbook.py` is the reference tool of the handbook specification: every release
of handbook-base and every handbook release built from it ships it. This document describes how
it behaves. What a handbook, a repository and a conforming tool must do is in the
[specification](../spec/README.md); another implementation may differ wherever this document goes
beyond it.

It needs Python 3.11 or later with `jsonschema` 4.18 or later. Findings, `--json` and the exit
codes follow [tooling][common-tooling] of common; every error it reports carries a hint, and a hint
that points into the specification names the file in the vendored release.

## 📁 Files

`tools/handbook.py` is the entry point and the only executable file; the code is in the package
`tools/handbook_tool/` next to it, which every release ships with it, together with
`oc_release.py` and `oc_tools.py` of common (the release library and the code the tools of the
bases share, such as the findings model and `REUSE.toml`). In the repository of handbook-base, both
come from the vendored release of common in `external/common/tools/`. The tool writes no byte code
into the release it runs from.

| Module | What it holds |
| --- | --- |
| `base` | The paths of the tool and of common, its version, the constants and the findings (an adapter of those of `oc_tools`). |
| `text`, `files`, `labels`, `model` | Text and Markdown helpers; reading profiles, catalogues and releases; the labels of the handbook's language; rules and kit components. |
| `profile`, `check`, `build` | A profile with its catalogue (`Handbook`, with its checks and its rendering) and a built release in its place (`ReleaseHandbook`); `check --since`; the release and `build`. |
| `repository`, `runner`, `audit`, `report` | What a repository declares, holds and is called; the runner of the kit's checks; `audit` and its Markdown report. |
| `apply`, `init`, `update`, `cli` | `apply`, `init` and `init-repository`, `update`, and the command line. |

## 💻 Command lines

```sh
python3 handbook-base/dist/tools/handbook.py init handbook --name "Example Co" \
  --licence CC-BY-4.0 --copyright "2026 Example Co" --packs core,software --language en
python3 external/handbook-base/tools/handbook.py check . --json
python3 external/handbook-base/tools/handbook.py check . --since ../handbook-1.3.0/dist
python3 external/handbook-base/tools/handbook.py check . --since ../old-ids.txt   # moving an own handbook
python3 external/handbook-base/tools/handbook.py build .
python3 external/handbook-base/tools/handbook.py build . --check
python3 external/handbook-base/tools/handbook.py build . --since ../handbook-1.3.0/dist
python3 external/handbook-base/tools/handbook.py update .          # to the latest release of handbook-base
python3 external/handbook-base/tools/handbook.py update . 1.2.0
python3 external/handbook-base/tools/handbook.py audit . ../website ../deploy-bot --markdown conformance.md
python3 external/handbook-base/tools/handbook.py audit . ../website --json --report audit.json
python3 external/handbook-base/tools/handbook.py audit . ../website --network   # also checks that need it
python3 external/handbook-base/tools/handbook.py audit . ../website --strict    # a hard gate: listed warnings become errors
python3 external/handbook-base/tools/handbook.py init-repository ../website --kind code,docs \
  --visibility public --source dist --licence Apache-2.0 --copyright "2026 Example Co"
python3 external/handbook-base/tools/handbook.py apply ../website
python3 external/handbook-base/tools/handbook.py apply ../website --check
# in a repository, with the tool of its vendored handbook release:
python3 external/handbook/tools/handbook.py apply . --check
python3 external/handbook/tools/handbook.py audit external/handbook/ . --markdown conformance.md
```

Every command takes `--json` and then prints its findings in the shared format instead of its
text; the audit's report files are written all the same.

## 🚀 init

`init` writes a new handbook repository:

- `handbook.toml` with the given name, language, packs, licence, copyright and release name
  (default `<name>/handbook`), and the parameters of the packs as comments;
- `repository.toml` with the repository's name: from `--repository`, else from the Git remote
  `origin`, else from the folder of the main working tree (never from a linked worktree's folder),
  else from the folder;
- `VERSION` 0.1.0, `CHANGELOG.md` with its section and a commented `exceptions.toml`;
- `AGENTS.md` with its commands and where deviations are, and `README.md`;
- `.gitattributes` (LF line endings, see
  [releases](../external/common/spec/releases.md#line-endings-and-executable-files)), `REUSE.toml`
  and the licence texts in `LICENSES/`;
- a `vendir.yml` that vendors handbook-base into `external/handbook-base/`, from Git
  (`--source <URL> --ref vX.Y.Z`, by default the tag of the tool's own release) or from a folder
  (`--source <path to dist/>`).

How it writes them:

- A folder is named relative to the repository, so both can move together, unless they share only
  the root or the home folder, as with a temporary copy: then the path is absolute and marked as
  one of this machine, to be replaced by the Git source.
- `AGENTS.md`, `README.md` and `CHANGELOG.md` are written in the handbook's language through the
  labels of `locales/`; the configuration files keep English comments.
- Licence texts that the release of handbook-base ships are copied; for any other licence it writes
  a placeholder that `check` reports until people replace it: for an SPDX licence with the link to
  its text on spdx.org, for `LicenseRef-…` with a request for the terms they chose. `init` warns
  about a placeholder only while the file is one, not about a licence text it kept.
- It refuses a folder that is not empty, and with `--force` adds only the missing files; it never
  replaces a file. Once handbook-base is vendored, `check` and `build` pass.

## 🚀 init-repository

`init-repository` writes the [repository declaration](../spec/profiles.md#repository-declaration)
of a consuming repository, with `handbook_dir` when `--handbook-dir` is not the default and a
commented example of an `[[explanation]]`, `.gitattributes`, and its `AGENTS.md` with the
instruction to read `.agents/handbook.md`, the commands that apply and audit with the vendored
release, and a line that says the repository's deviations are in `repository.toml`; an existing
`AGENTS.md` stays as it is.

- The text follows `--language`, by default the language of the release in `--source`, of the
  release vendored in the repository, of the tool's own release or of the profile `handbook.toml`
  in the current folder.
- With `--source` it writes a `vendir.yml` that vendors the handbook release into `handbook_dir`,
  from Git or from a folder (a path counts from the current folder). A source folder in a linked
  Git worktree is written as an absolute path marked as one of this machine, like a temporary copy.
- With `--licence` and `--copyright` it writes a `REUSE.toml` for the repository's own files and
  their licence text; a folder that keeps a licence text of its own other than that licence, such
  as `src/fonts/OFL-1.1.txt`, gets an annotation with its licence and a warning to add the
  copyright line of its files. A licence text is a file `<identifier>.txt` of a common SPDX
  licence or of a `LicenseRef-…`, among the repository's own files ([apply](#-apply)).
- It never replaces a file. The name comes from `--name`, else from Git as for `init`.
- When `--source` names the folder of a handbook release, or the tool is the one of a handbook
  release, it writes with that release's labels, so an organisation whose own rule asks for a line
  in `AGENTS.md` overrides the label `agents_read` in its `locales/`; and a scaffold of that release
  whose target is `AGENTS.md`, `.gitattributes` or `REUSE.toml` and that applies to the repository
  takes the place of the file, for `apply` to copy.

## ✅ check and build

`check` validates what [profiles](../spec/profiles.md#tools) lists; `build` runs
the same checks first, stops on an error and writes to `dist/` next to `handbook.toml` unless
`--out` names another folder. `build --check` rebuilds and compares with `dist/`, also the
executable bits, and accepts no link there.

An error means that something breaks: a file the tool cannot read, a format or field it relies on,
a reference that leads nowhere, a vendored release that does not verify, a licence text that is
missing, an explanation of a `MUST` rule. What breaks nothing is a warning or a note, and `check`
and `build` pass with it, among them:

- a missing `CHANGELOG.md` or a missing section for `VERSION`;
- a rule without `## Why`, a title over 80 or a short text over 120 characters (also of an
  amendment), and a core over its budget in `[settings.core]`;
- an emoji in an own text that reaches the files for agents, a legend key the build does not use
  and a legend value that is not one emoji;
- an entry in `kit.deselect` or `[areas]` that changes nothing, a licence on a
  component without files of its own, and an entry of `exceptions.toml` about a `MAY` rule or a
  rule outside the adopted packs (an exception of a `SHOULD` rule counts, with a note);
- an amendment, explanation or exception of a retired rule, and an old ID that `--since` maps to
  one: notes, which the build leaves out, with the rules that replace it in the hint;
- an own rule's translation of another revision, which the build skips for the canonical file.

An amendment of a `MUST` rule that has a text but no `short` is a warning, because the agents' core
would not show the stricter rule. Notes, such as amendments of `MUST` rules, new rules or a `short`
outside the core, are printed as their number only; `--verbose` prints them, and `--json` always has
them.

A rule's `applies_to` defaults to every repository and its `status` to `active`.

With `--since <previous dist>` both compare with the previous release: a rule ID, area or kit
component that is gone without a major version (in `0.x`, a minor version) is an error. A rule that
is gone because it was retired, new rules, and what is gone with a major version, are notes; a
major version whose changelog section has no `### Migration`, and a `VERSION` that is not later,
are warnings. The migration heading is found as `Migration` or as the label `changelog_migration`
of the handbook's language, each optionally after one emoji, such as `### 🧭 Migration`;
`#### Migration` or `### Migrations` is none.

When an organisation moves its own handbook onto the bases, `--since` takes a text file instead:
one old ID per line, optionally followed by the IDs that now carry it (`OPS-1 -> SEC-2, X-OPS-1`;
`#` starts a comment), or `-> retired` for a rule given up on purpose.

- An old ID without new IDs is found as itself or as `X-<old ID>`, or in `retired`; when it is
  found as a catalogue rule, a note names that rule's title, because the same ID may stand for
  another subject in the catalogue.
- Any other old ID is an error. A section of `VERSION` without `### Migration`, and a `VERSION`
  that is not a major version (`X.0.0`, at least `1.0.0`), are warnings: the first release on the
  bases changes the IDs for every repository.
- Every rule that no old ID leads to is noted as new, and an own rule `X-<old ID>` beside the
  catalogue rule `<old ID>` counts as kept.
- Once the repository vendors a release of its own that was built from handbook-base, the two warnings
  about a first release no longer apply, so a gate may keep the file of old IDs.

### How the build writes

- The agents' core has one line for each area, which names its file and the families of its rules,
  and one for each core rule. With the packs of a software organisation, that is 12 areas and up to
  30 rules in about 55 lines and 900 words; with `rules = "all"`, about 90 lines.
- The line of a rule with an amendment that has a `short` reads, for example,
  `- **AGT-4** (MUST): <the rule's short> Example Co: <the amendment's short>`.

## 🔄 update

`update <profile> [<version>]` moves the handbook repository to another release of handbook-base, by
default the latest release tag of the Git source in `vendir.yml` (`git ls-remote`, without
pre-releases). It works only in the working tree and never commits, tags or pushes:

1. It names the source and the release. It raises the `ref` of handbook-base in `vendir.yml`,
   changing nothing else in the file, and runs `vendir sync --directory <folder>` for this release
   alone, so another source that cannot be read here does not matter. Without vendir it says how to
   update by hand. Then it names the commit that `vendir.lock.yml` records.
2. It prints what changed: the sections of the changelog of handbook-base between the two releases,
   the new and retired rules, the rules with another revision and which of them the organisation
   amends, amendments of retired rules, and the sentences of amendments whose words the rule or a
   text of a pack now nearly all holds and did not before. The comparison knows words, not duties:
   for a `MUST` rule it is a warning, because the text may ask for less, such as "only on
   instruction" where the amendment says "not even on instruction", or be a `SHOULD` rule. People
   decide what goes.
3. It runs `check` and `build` with the tool of the new release, and stops at the first one with an
   error (exit code 1). Then it compares the new `dist/` with the one before and names the own rules
   and the amendments of `MUST` rules that the agents' core no longer shows.

So `update` runs code of the source that `vendir.yml` names, before anyone has read the change. It
does not check the signature of the tag. In a repository that is not your own, read the `url` in
`vendir.yml` first. To read the code before it runs, raise the `ref` and run `vendir sync` by hand,
review the diff, then run `check` and `build`.

When it cannot go on, because vendir is missing or the source cannot be read (exit code 2), or when
it is interrupted (Ctrl-C) or asked to terminate, it puts `vendir.yml`, `vendir.lock.yml` and the
vendored release back.

Then people read the changes, delete amendments that say something twice, raise `VERSION`, write the
changelog, build again, vendor the handbook's own release and run `apply`; before that, the
repository still vendors its old handbook, so `update` does not run `apply` itself. Best run the
command from a checkout of the new release, `python3 ../handbook-base/dist/tools/handbook.py
update .`, because the vendored tool compares as its own version did: before 0.5.0 it lacks the
command, and that of 0.5.0 advises deleting sentences that ask for more than the rule.

## 📥 apply

`apply` delivers the [kit](../spec/kit.md#in-the-build-and-in-repositories) into a repository;
`apply --check` changes nothing and fails when a link is missing or wrong.

- Without `handbook_dir` in `repository.toml`, it takes `external/handbook/` when a release lies
  there, and otherwise the one folder up to two levels deep whose release names that very folder,
  such as `dist/handbook/` of a handbook repository that follows its own release.
- The repository's own files, among which it looks for licence texts, are in a Git working tree
  those that Git tracks or would track (`.gitignore` applies; `git ls-files` runs with
  `core.fsmonitor` turned off, so the repository's configuration starts no program), and otherwise
  the files outside tool folders such as `.venv/`, `.direnv/`, `.claude/` and `node_modules/`.
- It creates new files exclusively, so a file that appears meanwhile is never overwritten.
- It links `.claude/skills` to the skills folder (`claude-skills`) after every other target, since
  these may create the folder. A folder or another link at that place stays, and without a skills
  folder it links nothing.
- It copies no `scripts/check` when `check_command` in `repository.toml` names a gate that does not
  run it, such as `npm run check`.
- A scaffold target that exists is kept and never merged into: when it differs from the release's
  copy, such as a `.claude/settings.json` that lacks rules of `claude-settings`, the note says so
  and names the copy to compare it with.
- It removes a link only when it leads into the vendored handbook and its file is gone there, after
  the release was verified. Worktrees and submodules inside the repository are left alone.

### Symbolic links on Windows

Where Windows allows no symbolic links, `apply` copies the file instead. After an update of the
handbook, delete the copies that `apply --check` names and run `apply` again. For links, turn on
Developer Mode and `git config core.symlinks true` before the checkout, or work in WSL. Without
them, Git checks a committed link out as a small text file; `apply` and the audit say so.

## 🔍 audit

`audit` takes the profile folder or a built handbook release, then the repositories. It prints the
errors and warnings with what to do and one line with their number. `--verbose` prints the whole
conformance report of [deviations](../spec/deviations.md#audit-and-conformance-report) in Markdown,
`--markdown FILE` writes it and `--report FILE` does so as JSON; `--strict` makes the
warnings that [deviations](../spec/deviations.md#audit-and-conformance-report) lists errors, for a
hard gate, `--all` says that the repositories given are all of the organisation's, `--network` also
runs the checks that need the network and `--no-checks` runs none. When checks that apply did not run,
a note names them and the summary counts them, so that "0 errors" does not read as if they had
passed.

- **Tags of vendored releases.** For every vendored release that `vendir.yml` takes from a tag
  `vX.Y.Z`, the audit compares the tag with the version in the release's manifest and reports a
  difference as an error, with the hint to run `vendir sync --lazy=false`: an update service that
  cannot read one source changes only the tag, and the old release still matches its own manifest.
  It compares no other ref, and nothing when it cannot read `vendir.yml`.
- **Files that are no files.** The audit and the checks read a file of a repository only when it is
  a regular one of at most 16 MiB, for a check 1 MiB. A link to a pipe or a device counts like a
  file that cannot be read, so it stops nothing.
- **Git sources of vendored releases.** For every content of `vendir.yml` with a `git` source whose
  folder holds a release, the audit compares the owner in the URL (the first part of its path,
  ignoring case, for `https://`, `ssh://` and `git@host:path`) with that of the release's manifest
  name and warns about another owner, such as the old name of a renamed organisation, whose
  forwarding anyone can take over who registers that name. With `--network` it also asks each
  `https://` source once, as `git` does (`<url>/info/refs?service=git-upload-pack`), and warns when
  the platform answers with a redirect, naming where it leads; it follows nothing, and a source it
  cannot reach, or whose URL is not valid, is a note; the owner is the first part of the path, so a
  group below the owner, such as `example-co/infra/handbook`, is no other owner, and an npm scope
  such as `@example-co/brand` in a manifest names none. `vendir.yml` is
  read with `vendir_contents` of `oc_release.py`, without a YAML library; a file it cannot read is
  skipped.

The findings object and the JSON report keep the English text of every finding; the Markdown
conformance report shows the audit's findings and their hints in the handbook's language (labels
`audit_<key>` and `audit_<key>_hint` of `locales/`, which an organisation can override like every
label). Messages of a check and of the schemas stay as they are written.

### Checks

The audit runs the [checks](../spec/kit.md#checks) of its own handbook release as follows.

- **Environment.** The check runs with the repository as working directory and only these
  variables: a search path of only the absolute folders outside the repository, the home and
  temporary folders, the language settings, `PYTHONUTF8=1` and, on Windows,
  `NoDefaultCurrentDirectoryInExePath=1`; none of the audit's other variables, such as tokens or
  proxy settings, also not for a check with `network = true`.
- **Python.** A Python check runs isolated in UTF-8 mode with the audit's own interpreter
  (`python3 -I -B -X utf8`), so neither the folder of the check nor `PYTHONPATH` or the user's
  modules come before the standard library.
- **Requirements.** The packages of `requirements` belong in the environment of the Python that
  runs the audit, such as a virtual environment or a Nix `python3.withPackages`, never in
  `PYTHONPATH`, which the isolated check ignores. Before it starts the check, the audit asks that
  interpreter, isolated like the check, whether it has them.
- **Options.** The check gets the options of its entry in `kit.json`, with the handbook's values;
  only an option that a rule declares `per_repository`, such as `check_command`, takes the value of
  the repository's `repository.toml` instead, when it is text and within the parameter's `enum`.
- **Aspects.** An explanation that names `<check>:<aspect>` silences the findings whose `aspect` is
  that one; a finding without `aspect`, and a check that could not run, stay at their level.
- **Limits.** The audit reads at most 1 MiB of each output stream while it is written and stops a
  check after 60 seconds or once it prints more.
- **Ending.** It then ends the check with every process it started: on POSIX the check leads a
  process group of its own, which the audit kills; on Windows it gets a process group of its own,
  but the standard library ends only the check itself, not processes it started.

### Gates that check a copy

Some gates check a copy of the working tree without `.git`, such as a snapshot for a build sandbox.
What would be committed is unknown there, as in a copy in an ignored folder of the repository, such
as `.cache/`, so `no-secret-files` does not run: the audit lists it as skipped, counts it in its
summary and warns with `--strict`. Let such a gate audit the repository itself, whose path it notes
before it changes into the copy; the tool may be the one in the copy:

```sh
python3 external/handbook/tools/handbook.py audit external/handbook/ "$repository" --strict
```

Or run that check alone in the repository, before the copy is made. It needs only Python and Git,
and exits with 1 when it finds something. A `.git` in the copy that leads nowhere, such as the file
of a linked worktree, is an error: leave it out of the copy.

```sh
python3 external/handbook/kit/no-secret-files/check.py .
```

### Checks of the catalogue

Of the catalogue's checks, `no-secret-files` runs Git with `core.fsmonitor` turned off, so the
repository's configuration starts no program. It reads tracked files from the index, so also a key
that was deleted only on disk, and all files from the working tree, but for a tracked file that a
filter such as git-crypt changes on its way into the index. It reads files up to 64 KiB, and those
with the name of a key up to 1 MiB. `hooks-path` only asks Git for `core.hooksPath`, `deny-rules`
compares patterns and says a rule is missing when in doubt, `workflow-pins` reads workflow files and
the actions below `.github/actions/` line by line (what it does not see is in the head of its
`check.py`), `update-gate` does not know the main branch for sure, so it checks every workflow whose
filter names anything but clearly another branch, such as `release/**` or `v*`, `renovate-pin` reads
the first configuration in Renovate's order, only as plain JSON, and `external-releases` verifies
with `oc_release.py` of the release it ships in, reads no folder that is or lies behind a symbolic
link, and verifies a release in full when `vendir.yml` uses YAML beyond the plain block form.

[common-tooling]: ../external/common/spec/tooling.md
