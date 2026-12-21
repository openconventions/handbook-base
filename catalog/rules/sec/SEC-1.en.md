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
hold them, such as `.env` files; commit only templates with placeholders, such as `.env.example`
or one per stage like `.env.production.example`. Do not write
secrets into logs, output, build outputs or messages.

Agents never read or change files with real secrets and use logins, such as an SSH agent or the
login of a command-line tool, without reading keys or tokens. Where a tool can block reading such
files, that block is the recommended safeguard (DOC-4); it covers only that tool, not a shell or
another agent.

If a secret was committed or shown anyway, treat it as leaked: revoke or rotate it first, then
clean up.

## Why

Every clone copies the whole history, and a removed file stays in every copy made before. What an
agent reads goes to the model's provider and can come back in output or summaries. A technical
block still holds when an agent loses sight of the written rule in a long run.

## Example

In the reference setup, `.claude/settings.json` denies Claude Code `Read` and `Edit` of
`**/.env`, `**/.env.*`, private keys and key stores (`**/*.pem`, `**/*.key`, `**/id_ed25519*` …)
and exempts the templates (`!**/.env.example`, `!**/.env.*.example`, `!**/.env.sample`,
`!**/.env.template`), so the placeholders stay readable. The denial covers Claude Code's
own file tools, not a shell or other programs, which is why the secrets never sit in the
repository in plain text. `.gitignore` keeps `.env` files out of version control and lets the
templates through, so nobody commits one by accident.
