# Kit

A handbook release carries more than rules: files that help a repository follow them, such as an
agent skill, a hook, a configuration preset, a template or a workflow. The kit is the set of these
files, one component per folder, modelled on Dev Container Features and Agent Skills. Components
work in any field; a template for decision records helps a school as much as a software team.

## Components

A component MUST be a folder `kit/<id>/` with a `component.toml`, valid against
[`component.schema.json`](../schemas/v1/component.schema.json), and the files it names. The
catalogue's components live in `kit/` of handbook-base; an organisation adds its own in `kit/` of
its handbook repository, with IDs that start with `x-`.

<!-- validate: component.schema.json -->
```toml
id = "review-deviations"
kind = "skill"
pack = "core"
description = "An agent skill that checks the rules and deviations a change touches before it is made."
licence = "CC-BY-4.0"
applies_to = { kind = ["all"], visibility = ["all"] }
implements = ["PRE-1"]
delivery = "reference"
templated = ["SKILL.md"]

[options.skills_dir]
description = "Folder of a repository from which agents load skills in the Agent Skills format."
default = ".agents/skills/"

[[targets]]
source = "SKILL.md"
path = "{{skills_dir}}/review-deviations/SKILL.md"
```

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | Equals the folder name; own components start with `x-`. |
| `kind` | yes | `skill`, `hook`, `config`, `template`, `workflow`, `script`, or an own kind starting with `x-`. |
| `pack` | yes | The pack the component belongs to; only components of adopted packs are part of a handbook. |
| `description` | yes | One line that says what the component is for. |
| `licence` | for own files | The SPDX identifier of the licence of the component's own files, see [licences](#licences). A component whose targets are all `release` files leaves it out: those files carry the release's licence. |
| `applies_to` | yes | Repository kinds and visibility, as for [rules](rules.md#fields). |
| `implements` | no | IDs of the rules the component helps to follow. A component never replaces a rule: a repository that deselects it still follows the rule some other way. |
| `delivery` | yes | `reference` or `scaffold`, see below. |
| `replaces` | no | Own components only: the catalogue component this one takes the place of. |
| `options` | no | Parameters of the component, declared like [rule parameters](rules.md#parameters). |
| `targets` | yes | Files to deliver: `source`, a file of the component, or `release`, a file the build writes for the rules (such as `agents/handbook.md`); and `path`, relative to the repository. |
| `templated` | no | Sources whose `{{parameters}}` the build fills in. Other files are copied byte for byte. |
| `executable` | no | Sources that are executable, such as hooks and scripts. |

### Parameters

Options share one namespace with the parameters of rules: an option with the name of a rule
parameter MUST declare the same `default` and `enum`, and an organisation sets both in `[params]`
of `handbook.toml`. A target path or a templated file MAY use the parameters of rules and the
component's own options, not the options of other components.

Only a name of lower-case letters, digits and underscores in double braces, such as
`{{decisions_dir}}` or `{{ ci_image }}`, and not preceded by `$`, is a parameter; an undeclared
one is an error. Anything else in braces stays as it is: expressions such as
`${{ github.ref == 'refs/heads/main' }}` or `${{ runner }}` of a workflow, and Jinja expressions
with dots, filters or operators. A plain `{{ name }}` in a templated file is always a parameter,
so a templated file that needs Jinja-style variables of its own uses other names for them, or
the file is not templated.

Paths are joined as written and then normalised, so `{{decisions_dir}}/template.md` works with and
without a final slash in the value. A path MUST stay inside the repository and MUST NOT lie in
`.git/` or in the folder of the vendored handbook; two components with the same target path are
an error. A hook therefore goes to a folder such as `.githooks/` that the repository names in
`core.hooksPath`.

### Languages

A text file MAY come in other languages next to the English one: `template.de.md` next to
`template.md`. The build ships the file in the handbook's language under the English name, falling
back like rules to the primary subtag and then to English, and reports the fallback when a
component has other languages but not this one.

### Replacing a catalogue component

An organisation that needs a different file replaces a catalogue component with an own one that
names it in `replaces` and delivers exactly the same target paths. The catalogue component is then
left out of the handbook, `check` reports the replacement, and `kit.json` and the audit name it.
Replacing is not a deviation; deselecting in a single repository works through its
[declaration](profiles.md#repository-declaration).

## Delivery

- **`reference`**: the file stays in the vendored handbook release and stays current with it. The
  repository points to it with a relative symbolic link from the target path to the vendored file.
  A repository that needs a different file deselects the component.
- **`scaffold`**: the file is copied into the repository once, if the target path does not exist,
  and from then on belongs to the repository. A later release never changes it.

On a system without symbolic links, a link becomes a small text file that holds the link's
target. Git on Windows does this unless symbolic links are turned on: Developer Mode (or the right
to create symbolic links) and `git config core.symlinks true` before the checkout, or work in WSL,
where links work as on Linux. `apply` and the audit recognise such a file and name the cause in
their hint; check the file out again once links work, or deselect the component and keep a file
of your own.

## In the build and in repositories

The build copies the files of every component of the handbook into `kit/<id>/` of the release,
fills in the templated ones, marks executable ones in the manifest and lists every component with
its resolved target paths in `kit.json`, valid against
[`kit.schema.json`](../schemas/v1/kit.schema.json). `kit.json` also names the `handbook_dir` the
release was built for, and `apply` refuses a repository whose `handbook_dir` differs, because the
generated files name that folder.

A repository chooses through its [declaration](profiles.md#repository-declaration): a component
applies when its `applies_to` covers the repository's kind and visibility and its ID is not in
`kit.deselect`. Deselecting a component is not a deviation.

The reference implementation:

```sh
python3 external/handbook-base/tools/handbook.py apply ../website
python3 external/handbook-base/tools/handbook.py apply ../website --check
```

`apply` reads `repository.toml`, verifies the vendored release and validates its `kit.json`. It
creates the links of the applicable `reference` components, copies missing `scaffold` targets and
copies the licence texts that the repository's `LICENSES/` lacks, of the handbook release and of
every other vendored release it finds next to it and in `external/` (a folder with a
`manifest.json`, such as the brand's). It never
overwrites a file or a link, creates new files exclusively, and judges every path on its resolved
form: nothing is written through a folder link that leads out of the repository, into `.git/` or
into the vendored handbook, whatever the spelling or case of the path. A path that already exists
is kept and, for a `reference` component, reported as a problem, and a path that cannot be
written is reported and the other targets are still handled. `apply` never removes anything,
also no licence text ([licences][common-releases-licences]). The handbook repository applies the kit
to itself like every other repository, once it has vendored its own release: first `build`, then
vendor, then `apply` ([consuming repositories](profiles.md#consuming-repositories)). `--check` changes
nothing and fails when a link is missing or wrong. A deleted scaffold comes back with the next
`apply`; to stop that, deselect the component.

The [audit](deviations.md#audit-and-conformance-report) lists the components with their licences,
the rules they implement and what they replace. It reports missing and wrong links, links checked
out as text files, links into the vendored handbook whose file the release no longer ships (such
as those of a removed component) and missing licence texts as warnings, a broken link and a
target outside the repository as errors. A scaffold copy that differs from the original in the
release is a note: the copy belongs to the repository, and the note says where to compare it when
the release changes.

## Licences

Each component names the licence of its files, and the build ships the licence text of every
component it ships ([licences][common-releases-licences]). The kit of Open Conventions follows
decision 0023 of the project:

- templates delivered as `scaffold` are CC0-1.0: a copied file belongs to the repository and takes
  its licence, without attribution;
- hooks, scripts, workflows and configuration are Apache-2.0, like all code;
- agent skills and other texts are CC BY 4.0, like the catalogue.

An organisation names the licence of its own components the same way; for scaffolds, a licence
that lets the copy belong to the repository is the practical choice.

## Seed components

| Component | Kind | Delivery | Licence | Implements |
| --- | --- | --- | --- | --- |
| [`decision-record`](../kit/decision-record/) | template, in English and German | scaffold, to `{{decisions_dir}}/template.md` | CC0-1.0 | `DOC-7` |
| [`handbook-core`](../kit/handbook-core/) | config | reference, the agents' core to `.agents/handbook.md` | the release's | `AGT-3` |
| [`review-deviations`](../kit/review-deviations/) | skill in the [Agent Skills](https://agentskills.io/) format | reference, to `{{skills_dir}}/review-deviations/SKILL.md` | CC-BY-4.0 | `PRE-1` |
| [`editorconfig`](../kit/editorconfig/) | config, pack `software`, kind `code` | reference, to `.editorconfig` | Apache-2.0 | – |

[common-releases-licences]: ../external/common/spec/releases.md#licences
