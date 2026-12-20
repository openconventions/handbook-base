# Deviations

Every rule can be deviated from; what a deviation requires depends on the level of the rule. This
follows the "comply or explain" principle of corporate governance codes and the meaning of BCP 14.

| Level | Deviation | Record |
| --- | --- | --- |
| `MUST` | Only through a registered **exception**. | Exception entry with expiry. |
| `SHOULD` | Allowed with an **explanation**. | One reason, visible in the audit. |
| `MAY` | Free. | None. |

Setting a parameter in the handbook is never a deviation. A repository that sets a parameter in its
[declaration](profiles.md#repository-declaration) deviates only when its value is looser than the
handbook's (decision 0027 of the project).

## Explanations

An explanation MUST name the rule ID and give a reason of at least one full sentence: at least two
words and twelve characters, ending with a full stop, question mark or exclamation mark. In a
repository it is a list item `- ID: reason` under the heading "Deviations from the handbook" in
`AGENTS.md`, or under that heading in the handbook's language (the label `repository_deviations`
of `locales/`); case does not matter. A reason may continue on the next lines, indented or not, as
in Markdown, and counts as one item; a line that is one HTML comment (`<!-- … -->`) is ignored, as
is a line that only says the list is empty, such as `None.` (the label `none` in English or in the
handbook's language), and other text gives one finding per paragraph. Two forms of older handbooks
are read as well: one item for several rules with the same reason (`- DOC-7, GIT-1: reason`), and a
key in parentheses after an ID (`- AGT-4 (git_autonomy): reason`), which the audit ignores with a
note.

```markdown
## Deviations from the handbook

- DOC-7: Decisions live in the issue tracker of the client, who owns them.
```

The same list names `MUST` rules the repository does not follow; each of them needs a valid
exception in the organisation's handbook whose scope covers the repository.

For the whole organisation it is an `[[explanation]]` entry with `rule`, `scope` and `reason` in
`exceptions.toml` of the handbook repository. It MAY record the `revision` of the rule the reason
was given for; `check` then warns once the rule has a newer revision, so the reason is reviewed.
A rule announced to become `MUST` (`must_from`) makes `check` and the audit warn about every
explanation of it: from that version on, only an exception allows the deviation.

## Exceptions

An exception MUST be an entry in `exceptions.toml` of the organisation's handbook repository,
valid against [`exceptions.schema.json`](../schemas/v1/exceptions.schema.json), with:

| Field | Meaning |
| --- | --- |
| `rule` | The rule ID. |
| `revision` | The revision of the rule the exception was granted for. |
| `scope` | Repositories it covers, as names or globs; `"*"` for the whole organisation. |
| `reason` | Why the rule cannot be followed. |
| `risk` | What could go wrong because of the deviation. |
| `mitigation` | What reduces that risk meanwhile. |
| `approver` | The role that approved it. A one-person organisation names that person's role. |
| `granted` | Date of approval. |
| `expires` | Date after which the exception no longer counts. |
| `target` | Optional date by which the rule will be followed. |

<!-- validate: exceptions.schema.json -->
```toml
[[exception]]
rule = "AGT-4"
revision = 1
scope = ["deploy-bot"]
reason = "The repository's only purpose is the automated deployment of a static site."
risk = "A faulty merge reaches production without a separate release step."
mitigation = "Branch protection with a required preview check; rollback is one revert."
approver = "Owner"
granted = 2027-01-10
expires = 2028-01-10

[[explanation]]
rule = "DOC-7"
scope = ["client-*"]
reason = "Decisions for client projects live in the client's own tracker."
```

- An exception counts from `granted` to `expires`. `expires` MUST be later than `granted` and
  MUST NOT be later than `granted` plus `settings.exception_max_months` of the profile (default 12).
- `reason` MUST be at least one full sentence; `risk` and `mitigation` MUST NOT be empty.
- An exception stops counting when the rule's `revision` is higher than the one recorded; it
  counts again once someone has reviewed it and recorded the new revision. A recorded revision
  higher than the rule's is an error.
- Explanations name `SHOULD` rules and exceptions name `MUST` rules of the handbook; any other
  entry is an error. Scopes are repository names or globs matched against them.

## Audit and conformance report

The audit:

- MUST list every explanation and every exception, separately from passed checks.
- MUST report expired exceptions, exceptions for an outdated revision, and entries that no longer
  match any repository or rule.
- SHOULD produce a conformance report with every release of the handbook: the catalogue version,
  the packs, every deviation with its reason, and the exceptions with their expiry.

The reference implementation (`handbook.py audit`, see [profiles](profiles.md#reference-implementation))
also audits the repositories it is given. It takes the profile folder, or a built handbook
release such as the one vendored in a repository: a repository then audits itself with the tool
its release ships, and only the exceptions whose scope covers it count. It takes each
repository's name, repository kinds and visibility from its
[declaration](profiles.md#repository-declaration), reads the deviations in its
`AGENTS.md`, checks that it pins a handbook release that verifies against its manifest (rule
`AGT-3`), checks the links of the [kit components](kit.md) that apply to it and runs the
[checks](kit.md#checks) of its own handbook release that apply to it, never code of the
repository, whose findings join its own. Rules whose
`applies_to` does not cover a repository are neither required of it nor listed as its
deviations. The report lists the kit components with the rules they implement.

It reports as errors: expired exceptions, exceptions for an outdated revision, unknown rule IDs,
reasons shorter than a sentence, `MUST` deviations without a valid exception, a missing, foreign
or modified handbook release, an invalid `repository.toml`, a `handbook_dir` that differs from
the handbook's, a parameter in `repository.toml` that no rule declares, outside its allowed values
or looser than the handbook's without a deviation from the rules that use it, a broken link to a
kit component, a kit target outside the repository, errors of a check and a check that could not
run or misbehaved.
It reports as warnings: entries that match none of the audited repositories, a pinned release
whose version differs from the profile, a missing `repository.toml` (the folder name is used
instead), a deviation from a rule that does not apply, a missing or wrong link to a kit component,
a licence text of a vendored release, or one that the repository names and keeps in its sources,
that the repository's `LICENSES/` lacks, and warnings of a check. It exits non-zero when there is
an error.

The findings object and the JSON report keep the English text of every finding; the Markdown
conformance report shows the audit's findings and their hints in the handbook's language (labels
`audit_<key>` and `audit_<key>_hint` of `locales/`, which an organisation can override like every
label). Messages of a check and of the schemas stay as they are written.
