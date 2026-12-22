+++
id = "SEC-1"
pack = "core"
level = "MUST"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "Secrets stay out of repositories and agents' context"
short = "Secrets reach programs only from the environment or a secret store, never a repository, a log or an agent's context."
+++

## Rule

Programs get secrets, such as passwords, tokens and private keys, only from the environment or a
secret store, which may be encrypted files in the repository. Do not commit secrets or files that
hold them, such as `.env` files; commit only templates with placeholders, such as `.env.example`. Do
not write secrets into logs, output, build outputs or messages.

Agents never read or change files with real secrets and use logins, such as an SSH agent or the
login of a command-line tool, without reading keys or tokens. Where a tool can block reading such
files, use that block (DOC-4); it covers only that tool, not a shell or another agent.

If a secret was committed or shown anyway, treat it as leaked: revoke or rotate it first, then clean
up.

## Why

Every clone copies the whole history, and a removed file stays in every copy made before. What an
agent reads can come back in output or summaries, and goes to the model's provider unless the model
runs on the organisation's own machines. A technical block still holds when an agent loses sight of
the written rule in a long run.

## Example

The website sends mail through the club's mailbox. Its password lives in the club's password manager
and in the settings of the web server; the repository holds only `.env.example` with the line
`MAIL_PASSWORD=change-me`.
