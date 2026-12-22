+++
id = "AGT-8"
pack = "agents"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Parallel work stays apart"
short = "Parallel tasks get their own working copy, branch, ports and databases; nobody stops or resets the work of others."

[params.worktrees_dir]
description = "Folder for the working copies of parallel tasks made by hand, one folder per branch, relative to the repository."
default = "../<repo>.worktrees/"
+++

## Rule

When several agents or people work in one repository at the same time, give every task its own
working copy on its own branch, and its own ports, databases and containers. Keep the copies in
fixed places, never in a freely named folder: those an agent creates in an ignored folder that its
tool manages and cleans up, those made by hand in `{{worktrees_dir}}`, relative to the repository,
one folder per branch; a `<repo>` in it stands for the repository's name. Never stop, reset or
overwrite services, branches or changes of others. Run heavy commands under the locks or limits the
repository documents for them.

## Why

Two runs on the same working tree or database falsify each other, and a stopped service of someone
else costs that person their work. Fixed places keep a working copy from looking like a repository
of its own.

## Example

Two tasks run on `website` at once: the sign-up form in the copy `website.worktrees/sign-up` beside
the repository, the new footer in `website.worktrees/footer`, each with its own preview on its own
port.
