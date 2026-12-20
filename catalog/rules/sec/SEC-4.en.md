+++
id = "SEC-4"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
extensible = true
title = "Material from live systems and about people"
short = "Material from live systems, customers or members lives in `{{private_dir}}`, never in Git or a build."

[params.private_dir]
description = "Folder for material that never enters a repository, relative to the repository."
default = "../_private/<repo>/"
+++

## Rule

Keep exports, dumps, logs, screenshots and documents from live systems or about real people,
such as customers or members, in `{{private_dir}}`, relative to the repository; `<repo>` stands
for its name. Read them only when the task needs it, and never copy them, or names and figures
from them, into the repository, not even altered.

The default, `../_private/<repo>/`, lies outside the repository. If `{{private_dir}}` points to a
folder inside it, such as `.project-sources/`, ignore that folder in Git and keep it out of
builds, archives and build stores.

## Why

Files inside a working tree end up in commits, archives, build inputs and the context of agents
by accident. Outside the repository none of that can happen, which makes it the safer default; a
folder inside is closer at hand but stays safe only while every one of those exclusions holds.

## Example

To reproduce a bug, a support export goes to a folder `support` in `{{private_dir}}`; the test
that comes out of it uses a small, invented sample instead. The treasurer's bank export for the
annual accounts goes to `{{private_dir}}` too, and the repository keeps only the template of the
report. In the reference setup, the flake's source filter leaves such a folder inside the
repository out of the Nix store.
