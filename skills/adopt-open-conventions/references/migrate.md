# Moving an own handbook onto the bases

For an organisation that already has written rules, perhaps with its own IDs, tools and
templates, and moves them onto handbook-base. The steps of [handbook.md](handbook.md) still
apply; this page says how to carry over what exists without losing a rule. The terms are those
of the [glossary][common-glossary].

## 1. Inventory

First look for uncommitted and unmerged work in every checkout, and ask what it is and whether the
handbook, the brand or a product is about to change anyway. Then list everything the old handbook
has, with its place in the new one, before you write files. A brand or token set of the
organisation's own moves separately, after the handbook ([an existing
brand](brand.md#an-existing-brand), [an existing token
set](design-system.md#an-existing-token-set)):

| Old | New |
| --- | --- |
| A rule with an ID | A catalogue rule, an own rule `X-…`, or both (below) |
| A rule that is no longer used | An entry in `[[retired]]` of `handbook.toml`: its ID and reason, no rule file |
| A template, hook, agent skill, configuration file | An own kit component `kit/x-<id>/` ([kit][kit]) |
| An own check script or audit | An own kit component of kind `check` ([checks][kit-checks]) |
| A line that every `AGENTS.md` must carry | The label `agents_read` in `locales/<lang>.toml`, or an own scaffold of `AGENTS.md` |
| Emojis in headings | `[settings.docs]` ([two audiences][two-audiences]) |
| A size limit of the agents' file | `[settings.core]` with `max_lines` |
| The organisation's details on a rule the catalogue has | An amendment `amend/<ID>.<lang>.md` ([amendments][amendments]) |
| A repository's list of deviations in `AGENTS.md` | `[[explanation]]` entries in its `repository.toml` (section 6) |
| A version the texts name | The built-in parameter `{{release_version}}` |
| Text that is no rule ("how an agent finds the rules", "creating a repository") | An own page `pages/<key>.md` ([own pages][own-pages]) |
| Own titles of areas | `[areas]` under the area key, such as `security = { title = { de = "Sicherheit" } }` |
| A stricter setting of one repository | `[params]` in its `repository.toml`, for a parameter with an order |

## 2. IDs

Rule IDs are never reused, and consumers' `AGENTS.md` files, deviations and links name them, so
every old ID gets a documented successor:

- **Own rules** become `X-<old ID>` (`OPS-2` becomes `X-OPS-2`) when the old ID has the form
  `<FAMILY>-<n>`; any other old ID gets a new `X-` ID and a line in the mapping table. Own families
  map to areas in `[areas]` ([own rules][own-rules]).
- **An old rule that only adds to a catalogue rule** becomes an amendment `amend/<ID>.<lang>.md`
  with its text instead of an own rule `X-<old ID>`: every catalogue rule can be amended, so the
  organisation's details (its tools, paths, names) stay with the rule they belong to; on a `MUST`
  rule the amendment may only add obligations. Map the old ID to the
  catalogue ID in the mapping table. Keep an own rule only for a subject the catalogue does not
  have, such as the names of hosts.
- **An old ID equal to a catalogue ID** whose text is not the catalogue's: compare the two. If the
  catalogue rule says everything the old one did, the catalogue rule replaces it. If the old rule
  says more, keep that part as an amendment of the catalogue rule, or as an own rule `X-<old ID>`
  where it is another subject; where the old rule
  contradicts the catalogue rule, keep the own rule instead and record an explanation (`SHOULD`)
  or exception (`MUST`) of the catalogue rule in `exceptions.toml`.
- **Retired rules** go into `[[retired]]` with a reason of one sentence. A retired `X-` ID is never
  assigned again. An old rule given up without an own ID is `<old ID> -> retired` in the mapping
  table, with its reason in `### Migration` (`check` does not test the reason; the review does).

Keep the mapping as a text file in the handbook repository, such as `migration/old-ids.txt`, so
that the people and agents of every repository find it while they rename their deviations; link
it from `### Migration`. One old ID per line, followed by the IDs that now carry it where they are
not simply the same ID or `X-<old ID>`:

```text
# old ID   -> new IDs
AGT-3      -> AGT-3                 # its additions became an amendment
AGT-4      -> AGT-4, X-AGT-4        # an own rule on a subject beside the catalogue rule
OPS-1      -> SEC-2, X-OPS-1
DOC-2
ENV-5
WORK-3     -> retired
```

`check . --since migration/old-ids.txt` then proves that nothing is lost: every old ID is kept,
mapped or retired, or it is an error; every rule that no old ID leads to is noted as new, so you
review it with the operator. An old ID kept because the catalogue has a rule of that ID gets a note
with the catalogue rule's title: check that it is the same subject, and map it if not.

## 3. Levels and scope

Assign `level` and `applies_to` to every rule as [rules][levels-and-scope] says: comply or explain,
so `SHOULD` by default, `MUST` only where not following the rule clearly causes harm that is hard
to undo, and `applies_to` narrower than `all` only where the old text names the repositories it is
for. List every `MUST` and every narrowed scope you are unsure about as a question for the operator;
do not decide them silently. Where the catalogue applies a rule to fewer repositories than
the old handbook did, keep an own rule for the others only if they still need it.

## 4. Texts

- Carry the text over unchanged except for renamed IDs and statements about removed tools. Own
  rules stay in the handbook's language.
- Emojis belong in the legend `[settings.docs].emoji`; `check` warns about one left in an own
  text. Link to a rule by its stable anchor, its ID in lower case (`security.md#x-sec-1`).
- **Duties get lost when texts are shortened**, in every handbook moved so far, and only a review found
  it. Before you delete a sentence because a rule says it too, check that a `MUST` rule keeps the
  duty with the same strength: "not even on instruction" is more than "only on instruction", and a
  `SHOULD` rule keeps no duty.
- The agents' core has only the core rules (`spec/rules.md`, "Core rules"). Compare it with the old
  agents' file: a rule that every session needs and that is missing goes into `add` under
  `[settings.core]`, after the operator agreed.

## 5. The first release

The first release on the bases is best a major version for every repository, also when the old
handbook had none: raise `VERSION` above the old version (or to `1.0.0`) and write
`### Migration` in its section of `CHANGELOG.md` with what repositories change:

- the mapping table, or where it is;
- what each repository changes: vendor the new release into `handbook_dir`, write
  `repository.toml` (`init-repository`), run `apply` (remove old links that `apply` would keep, as
  it never replaces a file), move its deviations into `[[explanation]]` entries of
  `repository.toml` with the new IDs, and fix links to pages and anchors that changed;
- what is gone, such as old tools, and what replaces them.

Without them, `build --since migration/old-ids.txt` only warns.

## 6. Consumers

Move one repository first, audit it, then the others. For each: vendor the release, run
`init-repository` (it keeps existing files and says what to add by hand), `apply`, `audit`, and
replace old IDs in its `AGENTS.md`.

The audit reads a repository's deviations only from `repository.toml`, never from `AGENTS.md`.
Convert an old list, whatever its form (`- ID: reason` items, one item for several rules, a key in
parentheses after an ID, a table, bold IDs), into one entry per rule, and replace the list in
`AGENTS.md` with one line that says the deviations are in `repository.toml`:

```toml
# from the old item "- GIT-1, GIT-2: The editor of the hosting commits to main with its own messages."
[[explanation]]
rule = "GIT-1"
reason = "The editor of the hosting commits to main with its own messages."

[[explanation]]
rule = "GIT-2"
reason = "The editor of the hosting commits to main with its own messages."
```

An item for several rules becomes one entry per rule with the same reason; a line that only said
`None.` goes, and so does an item for a `MUST` rule, which needs an exception in the organisation's
`exceptions.toml` whose scope covers the repository instead. An item that only says where something
lives, such as where decisions are kept (DOC-7), is often compliance, not a deviation: move it into
the README or `AGENTS.md`. Where the old audit let a check pass because the rule was explained, name
that check in `checks` of the explanation; without it, the check's findings keep their level. A gate
command of the repository's own, which the old handbook listed, becomes `check_command` under
`[params]` of `repository.toml`, which is no deviation. Until every repository has moved, the old
handbook stays available at its old place.

Tell the repositories' people what gets stricter: AGT-4 makes pushing every version tag publishing,
and a release script must read `## [X.Y.Z] - <date>` of REL-2.

A public repository sets `"fetchChangeLogs": "off"` in its `renovate.json`, or Renovate copies the
release notes of private repositories into public pull requests. That includes repositories that
`apply` and the audit never see, such as the profile (`.github`); look for links and presets of the
old handbook there too.

### What to check

- Worth it: an independent review of the new handbook with a table of every `MUST` duty of the old
  one and where it is now; the audit of every repository; a trial of the release before its tag.
- Not worth it: builds of every product before and after an update that only changes the handbook,
  and a pull request of its own for the audit report, which goes into the next one.

### Before the first tags

Until the organisation's new handbook release is tagged, the other repositories vendor it from the
handbook branch's `dist/`. Keep the Git source as a comment in `vendir.yml`; the audit notes every
local source. The order that keeps `main` working: merge and tag the handbook, then in every other
repository switch `vendir.yml` to that tag, run `vendir sync --lazy=false` and merge. A worktree
path as a source disappears with the worktree, so never merge a repository that still vendors from
one. Vendor from a committed state: `git archive <commit> dist | tar -x -C <folder>`.

[common-glossary]: ../../../external/common/spec/glossary.md
[kit]: ../../../spec/kit.md
[kit-checks]: ../../../spec/kit.md#checks
[own-rules]: ../../../spec/profiles.md#own-rules
[own-pages]: ../../../spec/profiles.md#pages
[two-audiences]: ../../../spec/profiles.md#two-audiences
[amendments]: ../../../spec/profiles.md#amendments
[levels-and-scope]: ../../../spec/rules.md#levels-and-scope
