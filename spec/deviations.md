# Deviations

Every rule can be deviated from; what a deviation requires depends on the level of the rule. This
follows the "comply or explain" principle of corporate governance codes and the meaning of BCP 14.

| Level | Deviation | Record |
| --- | --- | --- |
| `MUST` | Only through a registered **exception**. | Exception entry of the organisation. |
| `SHOULD` | Allowed; an **explanation** says why. | One reason, recommended for a lasting departure; visible in the audit. |
| `MAY` | Free. | None. |

A `SHOULD` rule is a recommendation with a good default: a repository that departs from it for good
records one reason, so people, agents and the audit see that the departure is deliberate, and a
check's findings about the rule then say that it is explained. A passing choice, or one that the
rule itself allows, needs no record.

Setting a parameter in the handbook is never a deviation. A repository that sets a parameter in its
[declaration](profiles.md#repository-declaration) deviates only when its value is looser than the
handbook's (decision 0027 of the project). What agents may do has a limit that no exception moves:
what the handbook closes with `never` or `outside-production`, and with `agent_exceptions = "none"`
every parameter of AGT-4.

## Explanations

An explanation MUST name the rule ID and give a reason that is not empty. In a repository it is an
`[[explanation]]` entry in its [declaration](profiles.md#repository-declaration) `repository.toml`,
with `rule`, `reason` and optionally the `revision` of the rule the reason was given for; once the
rule has a newer revision, the audit asks for a review with a warning, and the explanation still
counts. Its optional `checks` names the [checks](kit.md#checks) whose findings about the rule are
part of the deviation: only their findings become notes; without `checks`, every finding keeps its
level and says that the rule is explained. An entry `<check>:<aspect>`, such as `update-gate:gate`,
names only the findings of one aspect that the check declares, so the other findings of the check,
such as those about secrets, keep their level. The repository's `AGENTS.md` says where its
deviations are and carries no list of them.

<!-- validate: repository.schema.json -->
```toml
name = "minutes"
kind = ["docs"]
visibility = "private"

[[explanation]]
rule = "DOC-8"
reason = "The scanned minutes keep the names the archive's scanner gives them, which its index uses."
revision = 1

[[explanation]]
rule = "GIT-1"
reason = "Content edits come from the editor of the hosting, which writes its own commit messages."
checks = ["x-commit-style"]   # its findings about GIT-1 no longer count
```

A deviation from a `MUST` rule needs only an exception in `exceptions.toml` of the organisation
whose scope covers the repository; `repository.toml` does not repeat it. An explanation of a `MUST`
rule there is a warning when such an exception covers the repository, and an error when none does,
because the rule is then unmet.

For the whole organisation it is an `[[explanation]]` entry with `rule`, `scope`, `reason` and
optionally `checks` in `exceptions.toml` of the handbook repository; `check` reports a name in
`checks` that is no check of the handbook implementing the rule. It MAY record the `revision` of the
rule the reason was given for; `check` then warns once the rule has a newer revision, so the reason
is reviewed, and the explanation still counts.

## Exceptions

An exception MUST be an entry in `exceptions.toml` of the organisation's handbook repository,
valid against [`exceptions.schema.json`](../schemas/v1/exceptions.schema.json). Only `rule`, `scope`
and `reason` are required; an organisation records as much more as its own governance asks for:

| Field | Required | Meaning |
| --- | --- | --- |
| `rule` | yes | The rule ID. |
| `scope` | yes | Repositories it covers, as names or globs; `"*"` for the whole organisation. |
| `reason` | yes | Why the rule is not followed; not empty. |
| `revision` | no | The revision of the rule the exception was granted for. |
| `risk` | no | What could go wrong because of the deviation. |
| `mitigation` | no | What reduces that risk meanwhile. |
| `approver` | no | The role that approved it. |
| `granted` | no | Date of approval; the exception counts from then. |
| `expires` | no | Date after which the exception no longer counts. |
| `target` | no | Date by which the rule will be followed. |

<!-- validate: exceptions.schema.json -->
```toml
[[exception]]
rule = "SEC-2"
scope = ["shop-legacy"]
reason = "The old shop's test data still holds customer e-mail addresses until its replacement ships."
expires = 2027-06-30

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
rule = "GIT-1"
scope = ["website"]
reason = "Content edits come from the editor of the hosting, which writes its own commit messages."
```

- An exception counts from `granted`, if it names one, to `expires`, if it names one; there is no
  longest duration. `expires` MUST be later than `granted` when both are given. From 30 days before
  `expires` the audit warns; once it has passed, the exception no longer counts, so the `MUST` rule
  is unmet again for the repositories it covered.
- `reason` MUST NOT be empty.
- A rule whose `revision` is higher than the one an exception or explanation records asks for a
  review: `check` and the audit warn, and the entry still counts until someone has reviewed it and
  recorded the new revision. A recorded revision higher than the rule's is an error of `check`.
- Explanations name `SHOULD` rules and exceptions name `MUST` rules of the handbook. An explanation
  of a `MUST` rule is an error, because the rule would stay unmet; an exception of a `SHOULD` rule
  counts, and a note says that an explanation is enough; an entry about a `MAY` rule or a rule
  outside the adopted packs does nothing and is a warning, one about a retired rule a note, which
  the build and the audit leave out. Scopes are repository
  names or globs matched against them.

## Audit and conformance report

The audit:

- MUST list every explanation and every exception, separately from passed checks.
- MUST report expired exceptions, entries given for an older revision of their rule, and entries
  that no longer match any rule.
- SHOULD produce a conformance report with every release of the handbook: the catalogue version,
  the packs, every deviation with its reason, and the exceptions with their expiry.
- SHOULD name in its summary the checks that apply but did not run, so that a result without errors
  is not read as if they had passed.

The audit also audits the repositories it is given ([what a tool offers](profiles.md#tools)). It
takes the profile folder, or a built handbook release such as the one vendored in a repository: a
repository then audits itself with the tool its release ships, and only the exceptions whose scope
covers it count. It takes each repository's name, repository kinds and visibility from its
[declaration](profiles.md#repository-declaration), reads the explanations in it, checks that it pins
a handbook release that verifies against its manifest (rule `AGT-3`), checks the links of the [kit
components](kit.md) that apply to it and runs the [checks](kit.md#checks) of its own handbook
release that apply to it, never code of the repository, whose findings join its own. Rules whose
`applies_to` does not cover a repository are neither required of it nor listed as its deviations.
The report lists the kit components with the rules they implement.

The audit advises; it is no gate of paperwork. By default it reports as errors, and exits non-zero,
only where a rule that must hold is not met or the pinned rules cannot be trusted:

- a `MUST` rule left without a valid exception: an explanation of a `MUST` rule in `repository.toml`
  that no valid exception covers, and an expired exception of a `MUST` rule whose scope covers an
  audited repository (any expired one with `audit --all`); an expired exception of a `SHOULD` rule,
  or one that covers no audited repository, is a warning;
- an error of a [check](kit.md#checks) about a `MUST` rule, or of a check with `level = "error"`, and
  such a check that could not run or misbehaved;
- a vendored handbook release that cannot be trusted: one that does not verify against its
  manifest, a folder at `handbook_dir` that holds files but no `manifest.json`, a folder at
  `handbook_dir` that is a symbolic link or resolves outside the repository, a release of another
  name than the organisation's, and a release with the name and version of the auditor's own
  release whose files differ from it by the hashes of the two manifests;
- a parameter in `repository.toml` looser than the handbook's, by the `order` its rules declare,
  without a deviation from a `MUST` rule that uses it, or where AGT-4 allows none, a value outside
  the allowed values of a parameter with an `order`, and a `repository.toml` that does not parse,
  whose parameters the audit cannot see;
- two audited repositories that declare the same `name`, since the scope of an exception could match
  the wrong one;
- the profile itself, when `check` would report an error in it, and a handbook release that could
  not be built for the checks.

Everything else it reports is advice, a warning: an unknown rule ID or an empty reason in
`repository.toml`, an explanation of a rule that does not apply, of a `MAY` rule, of a rule
announced to become `MUST`, or for another revision of its rule, an exception that is not yet
granted or expires within 30 days, entries given for an older revision of their rule, a missing
handbook release or one of another version, a missing `repository.toml` or one that parses but is
invalid (the audit goes on with its name, parameters and explanations, else the folder name), a
`name` that differs from the one of the Git remote `origin` (a note where only the folder gives
one), the deselection of a check that is the only check of a `MUST` rule, a `handbook_dir` that
differs from the handbook's, a parameter looser than the handbook's that only `SHOULD` rules use
and no explanation covers, a parameter that no rule declares, outside its allowed values or another
value of a parameter without `order`, a missing, wrong or broken link to a kit component, a kit
target outside the repository, a licence text that the repository's `LICENSES/` lacks or that is
still the placeholder of an `init`, an explanation of a `MUST` rule that an exception already
covers, a check about other rules that could not run or misbehaved (a note where the repository
explains every rule it checks), the errors of a check that implements no rule, and the warnings of
a check. An entry of `exceptions.toml` that matches none of the audited repositories is a note,
since not every repository need be audited at once; with `audit --all`, which says the repositories
given are all of the organisation's, it is a warning. An explanation of a retired rule is a note,
so that an update that retires a rule breaks no gate. A handbook release that `vendir.yml` vendors
from a folder of this machine (`directory:`), like every other release so vendored, is a note too:
switch it to a Git tag before merging; it needs no explanation of CODE-8. The conformance report
lists notes in a section of their own, after the findings. `audit --strict` makes the following
warnings errors, for a hard gate in continuous integration: the unknown rule ID, the empty reason,
the missing or differing release, the invalid `repository.toml`, the other `handbook_dir`, the
unknown or disallowed parameter, the looser value of one that only `SHOULD` rules use and the other
value of one without `order`, the broken link, the kit target outside the repository, the check
that could not run or misbehaved and the errors of a check that implements no rule; the other
warnings stay warnings. It also makes one note a warning: a check that needs a Git working tree was
skipped, because the folder is none ([checks](kit.md#checks)).

### Threat model

The audit and its checks find the mistakes of people and agents who follow the handbook in good
faith. They are no security boundary against someone who controls a repository and wants to deceive
them: a repository can rewrite its vendored release together with its manifest, claim another
repository's name, deselect or remove a check, or keep files out of Git where a check cannot see
them. Review of changes and the permissions of the Git platform (who may push, who must approve)
cover that. What the audit does guarantee, for repositories that are not built to deceive it: a
`MUST` rule left without a valid exception fails it; a check of a `MUST` rule that cannot run, runs
out of time or floods its output fails it; a vendored release that differs from the auditor's own
release of the same name and version fails it; a parameter looser than a `MUST` rule allows fails
it. The
audit never runs code of an audited repository ([checks](kit.md#checks)).

The conformance report is written for people in the handbook's language; how the reference
implementation translates it is in [its documentation](../docs/reference-tool.md#-audit).
