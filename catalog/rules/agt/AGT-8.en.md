+++
id = "AGT-8"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Parallel work stays apart"
short = "Parallel tasks get their own working copy, branch, ports and databases; nobody stops or resets the work of others."
+++

## Rule

When several agents or people work in one repository at the same time, give every task its own
working copy on its own branch, and its own ports, databases and containers. Keep these copies in
the places the repository names: those an agent creates in an ignored folder that its tool cleans
up, those made by hand beside the repository, one folder per branch; never in a freely named
folder. Never stop, reset or overwrite services, branches or changes of others. Run heavy commands
under the locks or limits the repository documents for them.

## Why

Two runs on the same working tree or database falsify each other, and a stopped service of
someone else costs that person their work. With separate copies and services nothing interferes,
and every run can be traced on its own. Fixed places keep a working copy from looking like a
repository of its own.

## Example

In the reference setup, each task is a Git worktree. Claude Code creates its worktrees in
`.claude/worktrees/`, which `.gitignore` lists; a worktree made by hand for the branch
`feat/sign-up` lives in `website.worktrees/sign-up` beside the repository `website`, and its
development server runs on a port of its own.
