+++
id = "OSS-1"
pack = "oss"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["public"] }
revision = 2
status = "active"
title = "Licence, security policy and private reporting"
short = "A public repository states the licence of every file and has a security policy with a private way to report."
+++

## Rule

Give every file of a public repository a clear copyright and licence, with the full text of each
licence used in the repository, so that anyone may reuse it on known terms.

Add a security policy, `SECURITY.md`, that says how to report a vulnerability privately, never
through a public issue. Where the project can promise them, it also says how soon a reporter gets
an answer, how a fix is announced and which versions get security fixes; a small project that
promises nothing says so instead of inventing a time.

## Why

Without a licence, nobody may legally reuse the work, however public it is, and a licence per file
survives when files are copied elsewhere. A vulnerability reported in public is known to attackers
before it is fixed; a private channel with a promised answer is what makes people report instead
of posting it or giving up.

## Example

In the reference setup, the repository follows the [REUSE specification](https://reuse.software/):
licence texts in `LICENSES/`, SPDX headers or a `REUSE.toml`, and `reuse lint` in the check gate.
Its `SECURITY.md` points to GitHub's private vulnerability reporting and to
`security@example.com`, promises an answer within five working days and fixes for the latest
minor version.
