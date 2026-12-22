+++
id = "SEC-2"
pack = "core"
level = "MUST"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "No non-public personal data or runtime state in repositories"
short = "Personal data not meant for publication, runtime state, backups and dumps stay out of repositories and their history."
+++

## Rule

Do not commit personal data that is not meant for publication, such as lists of members or
customers, exports, filled-in forms or contact details taken from records, nor runtime state,
backups or database dumps. Do not write them into build outputs, stores that other users of a
machine can read, or kept logs either. Use invented data for tests, templates and examples, with
reserved domains such as `example.com`. Secrets are covered by SEC-1.

These stay allowed:

- what the organisation publishes on a legal basis, such as the imprint, the names of authors and
  rights holders, or photos and names with consent;
- minutes and other records that the organisation must keep, in a private repository that only the
  people entitled to them can read, with no more personal data than the record needs. Lists,
  attachments with personal details and everything that has to be deleted one day stay outside,
  because the history of a repository forgets nothing;
- pseudonymised research data; raw data that identifies people stays outside.

## Why

Every clone copies the whole history, and a removed file stays in every copy made before. Build
stores are often readable by every user of a machine. A person's data cannot be called back once
it has spread.

## Example

The template for the membership form is filled in with `jane.doe@example.com`; the real forms stay
in the club's member records. The minutes in the board's private repository say who was elected
treasurer; the attendance list with signatures stays in the board's files.
