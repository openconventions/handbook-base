+++
id = "SEC-4"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Material from live systems"
short = "Material from live systems or customers lives outside the repository in `{{private_dir}}`."

[params.private_dir]
description = "Folder for material that never enters a repository, relative to the repository."
default = "../_private/<repo>/"
+++

## Rule

Keep exports, dumps, logs, screenshots and documents from live systems or customers outside the
repository, in `{{private_dir}}`, relative to the repository; `<repo>` stands for its name. Do not
copy or link them into the repository; an ignored folder inside it is not enough.

## Why

Files inside a working tree end up in commits, archives and the context of agents by accident. A
fixed place next to the repository keeps them at hand without that risk.

## Example

To reproduce a bug, a support export goes to a folder `support` in `{{private_dir}}`; the test that
comes out of it uses a small, invented sample instead.
