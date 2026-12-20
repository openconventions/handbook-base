+++
id = "REPO-3"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "A repository becomes public only by decision"
short = "A repository becomes public only through a deliberate decision; without one, a new repository starts private."
+++

## Rule

Make a repository public only through a deliberate decision of the people or the role that the
organisation names for it, and record that decision (see DOC-7). Without such a decision, create a
new repository as private. A standing decision counts, such as an open-source project's decision
that its repositories are public from the start; a platform's default does not.

Before an existing repository becomes public, check its whole history, not only the current
files, for secrets and personal data (see SEC-1 and SEC-2).

## Why

A repository that was public by mistake cannot be taken back: clones, forks, caches and archives
keep what was visible. A private repository can be opened at any time.

## Example

The club's board decides in its meeting to open the `website` repository; the minutes record the
decision (GOV-1), and the secretary checks the history before switching it. An open-source project
records once that all its repositories are public, so it creates new ones public right away.
