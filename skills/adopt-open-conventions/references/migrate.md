# Moving an own handbook onto the bases

For an organisation that already has written rules, perhaps with its own IDs, tools and
templates, and moves them onto handbook-base. The steps of [handbook.md](handbook.md) still
apply; this page says how to carry over what exists without losing a rule. The terms are those
of the [glossary][common-glossary].

## 1. Inventory

List everything the old handbook has, with its place in the new one, before you write files:

| Old | New |
| --- | --- |
| A rule with an ID | A catalogue rule, an own rule `X-…`, or both (below) |
| A rule that is no longer used | An entry in `[[retired]]` of `handbook.toml`: its ID and reason, no rule file |
| A template, hook, agent skill, configuration file | An own kit component `kit/x-<id>/` ([kit][kit]) |
| An own check script or audit | An own kit component of kind `check` ([checks][kit-checks]) |
| A line that every `AGENTS.md` must carry | The label `agents_read` in `locales/<lang>.toml`, or an own scaffold of `AGENTS.md` |
| Emojis in headings and links between rules | `[settings.docs]` and `[settings.agents]` ([two audiences][two-audiences]) |
| A size limit of the agents' file | `[settings.core]` with `form`, `examples`, `max_lines`, `max_words` |
| A version the texts name | The built-in parameter `{{release_version}}` |

## 2. IDs

Rule IDs are never reused, and consumers' `AGENTS.md` files, deviations and links name them, so
every old ID gets a documented successor:

- **Own rules** become `X-<old ID>` (`OPS-2` becomes `X-OPS-2`) when the old ID has the form
  `<FAMILY>-<n>`; any other old ID gets a new `X-` ID and a line in the mapping table. Own families
  map to areas in `[areas]` ([own rules][own-rules]).
- **An old ID equal to a catalogue ID** whose text is not the catalogue's: compare the two. If the
  catalogue rule says everything the old one did, the catalogue rule replaces it. If the old rule
  says more or something else, keep that part as an own rule `X-<old ID>` beside the catalogue
  rule, starting with "In addition to <catalogue ID>"; where the old rule contradicts the
  catalogue rule, keep the own rule instead and record an explanation (`SHOULD`) or exception
  (`MUST`) of the catalogue rule in `exceptions.toml`.
- **Retired rules** go into `[[retired]]` with a reason of one sentence. A retired `X-` ID is never
  assigned again.

Keep the mapping as a text file next to the handbook repository, outside it, one old ID per line,
followed by the IDs that now carry it where they are not simply the same ID or `X-<old ID>`:

```text
# old ID   -> new IDs
AGT-3      -> AGT-3, X-AGT-3
OPS-1      -> SEC-2, X-OPS-1
DOC-2
ENV-5
```

`check . --since ../old-ids.txt` then proves that nothing is lost: every old ID is kept, mapped or
retired, or it is an error; every rule that no old ID leads to is noted as new, so you review it
with the people.

## 3. Levels and scope

Assign `level` and `applies_to` to every rule as [rules][levels-and-scope] says: comply or explain,
so `SHOULD` by default, `MUST` only where not following the rule clearly causes harm that is hard
to undo, and `applies_to` narrower than `all` only where the old text names the repositories it is
for. List every `MUST` and every narrowed scope you are unsure about as a question for the people;
do not decide them silently. A rule that the catalogue applies to fewer repositories than the old
handbook did gets a wider scope through `[[amend]]` with `applies_to`.

## 4. Texts

- Carry the text over unchanged except for renamed IDs and statements about removed tools. Own
  rules stay in the handbook's language.
- Move emojis out of running text into the legend `[settings.docs].emoji`; `check` warns about
  every emoji left in an own text. Links between rules may stay: set
  `[settings.agents] local_links = "text"` when the files for agents should read them as text, and
  link to a rule by its stable anchor, its ID in lower case (`security.md#x-sec-1`).
- If the agents' core grows beyond what the old handbook allowed, use `[settings.core]`
  (`form = "short"`, `examples = false`) and set the old limit as `max_lines` or `max_words`, so
  `check` keeps it.

## 5. The first release

The first release on the bases is a major version for every repository, also when the old
handbook had none: raise `VERSION` above the old version (or to `1.0.0`) and write
`### Migration` in its section of `CHANGELOG.md`:

- the mapping table, or where it is;
- what each repository changes: vendor the new release into `handbook_dir`, write
  `repository.toml` (`init-repository`), run `apply` (remove old links that `apply` would keep, as
  it never replaces a file), rename deviations in `AGENTS.md` to the new IDs, and fix links to
  pages and anchors that changed;
- what is gone, such as old tools, and what replaces them.

`build --since ../old-ids.txt` reports a missing `### Migration` as an error.

## 6. Consumers

Move one repository first, audit it, then the others. For each: vendor the release, run
`init-repository` (it keeps existing files and says what to add by hand), `apply`, `audit`, and
replace old IDs in its `AGENTS.md`. Until every repository has moved, the old handbook stays
available at its old place.

[common-glossary]: ../../../external/common/spec/glossary.md
[kit]: ../../../spec/kit.md
[kit-checks]: ../../../spec/kit.md#checks
[own-rules]: ../../../spec/profiles.md#own-rules
[two-audiences]: ../../../spec/profiles.md#two-audiences
[levels-and-scope]: ../../../spec/rules.md#levels-and-scope
