+++
id = "SEC-4"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 4
status = "active"
title = "Material from live systems and about people"
short = "Material from live systems, customers or members lives in `{{private_dir}}`, never in Git or a build."

[params.private_dir]
description = "Folder for material that never enters a repository, relative to the repository."
default = "../_private/<repo>/"
+++

## Rule

Keep exports, dumps, logs, screenshots and documents from live systems or about real people, such as
customers or members, in `{{private_dir}}`, relative to the repository; a `<repo>` in it stands for
the repository's name. Never copy them, or names and figures from them, into the repository, not
even altered.

Read them only when the task needs it. An agent reads there only what its task or the repository's
`AGENTS.md` explicitly allows; blocks in an agent's settings usually do not cover a folder outside
the repository. A stricter rule for agents, such as AGT-4 for real data of users, comes first.

A folder outside the repository is the safer place. If `{{private_dir}}` lies inside it, ignore that
folder in Git and keep it out of builds, archives and build stores.

## Why

Files inside a working tree end up in commits, archives, build inputs and the context of agents by
accident. Outside the repository none of that can happen; a folder inside stays safe only while
every one of those exclusions holds.

## Example

The treasurer's bank export for the annual accounts goes to `{{private_dir}}`, and the repository
keeps only the template of the report. A test that reproduces a member's problem uses a small,
invented sample.
