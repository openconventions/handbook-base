+++
id = "SEC-2"
pack = "core"
level = "MUST"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "No secrets or real personal data in repositories"
short = "Secrets and real personal data never enter a repository, its history or its build outputs."
+++

## Rule

Do not commit secrets, such as passwords, tokens or private keys, or real personal data, such as
lists of members or customers, contact details or photos of people, and do not write them into
build outputs or kept logs. Refer to secrets through the environment or a secret store, and use
invented or generated data for tests, templates and examples.

A repository made to hold real data, such as a research data set, keeps secrets out like every
other one; for the data itself, the organisation's own rules for that repository apply instead.

If a secret was committed anyway, treat it as leaked: revoke or rotate it first, then clean up.

## Why

Every clone copies the whole history, and a removed file stays in every copy made before. A leaked
secret or a person's data cannot be called back.

## Example

The application reads `DATABASE_URL` from the environment, and the repository ships `.env.example`
with placeholder values. The template for the membership form is filled in with
`jane.doe@example.com`; the real forms stay in the club's member records.
