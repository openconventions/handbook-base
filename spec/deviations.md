# Deviations

Every rule can be deviated from; what a deviation requires depends on the level of the rule. This
follows the "comply or explain" principle of corporate governance codes and the meaning of BCP 14.

| Level | Deviation | Record |
| --- | --- | --- |
| `MUST` | Only through a registered **exception**. | Exception entry with expiry. |
| `SHOULD` | Allowed with an **explanation**. | One reason, visible in the audit. |
| `MAY` | Free. | None. |

Setting a parameter is never a deviation.

## Explanations

An explanation MUST name the rule ID and give a reason of at least one full sentence. In a
repository it is a list item under "Deviations from the handbook" in `AGENTS.md`:

```markdown
## Deviations from the handbook

- DOC-7: Decisions live in the issue tracker of the client, who owns them.
```

For the whole organisation it is an `[[explanation]]` entry with `rule`, `scope` and `reason` in
`exceptions.toml` of the handbook repository.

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

- `expires` MUST NOT be later than `granted` plus `settings.exception_max_months` of the profile
  (default 12).
- An exception stops counting when the rule's `revision` is higher than the one recorded; it
  counts again once someone has reviewed it and recorded the new revision.

## Audit and conformance report

The audit:

- MUST list every explanation and every exception, separately from passed checks.
- MUST report expired exceptions, exceptions for an outdated revision, and entries that no longer
  match any repository or rule.
- SHOULD produce a conformance report with every release of the handbook: the catalogue version,
  the packs, every deviation with its reason, and the exceptions with their expiry.
