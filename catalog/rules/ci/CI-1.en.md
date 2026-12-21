+++
id = "CI-1"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Checks run locally first; CI runs on `{{ci_runs}}`"
short = "The check gate runs locally before work counts as done; CI runs by itself on `{{ci_runs}}`."

[params.ci_runs]
description = "When CI runs by itself."
default = "every-change"
enum = ["every-change", "releases-and-updates"]
order = ["releases-and-updates", "every-change"]
+++

## Rule

CI does not replace the local run of the whole gate that CODE-1 asks for before a change counts
as done.

CI runs by itself on `{{ci_runs}}`:

- `every-change`: CI runs the whole gate on every pull or merge request and on version tags.
- `releases-and-updates`: CI runs by itself only on version tags and on the branches of the
  update service (see CI-3), so the service can merge routine updates (see DEP-2). Everything
  else, such as full checks of a branch, long end-to-end tests or builds, runs on demand.

In both cases, a version tag builds and publishes the release (see REL-3), and a repository that
deploys from its main branch may run its deployment jobs on every push to it (see CI-2). With
`releases-and-updates`, any other trigger that runs by itself, such as a schedule or every push,
needs a reason under the repository's deviations.

## Why

A local run is there at once and costs nothing, and with the same pinned tools (see CODE-2) the own
machine checks what a runner would. A runner adds a fresh checkout: on every change it catches what
a local setup hid, while running only on tags and updates saves CI minutes where they are a
limited allowance and still checks the branches nobody sits at.

## Example

A public repository keeps `every-change`, since its minutes are free and contributors' pull
requests get checked on a clean machine. A private repository with a small allowance sets
`ci_runs = "releases-and-updates"`; in the reference setup, its people start a full run with
`gh workflow run check.yml --ref <branch>` when they want one.
