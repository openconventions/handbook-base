+++
id = "CI-1"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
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

The whole check gate runs locally before a change counts as done; CI does not replace that run.

CI runs by itself on `{{ci_runs}}`:

- `every-change`: it runs the whole gate on every pull or merge request and on version tags.
- `releases-and-updates`: it runs the gate on version tags and on the branches of the update service
  (CI-3), but not on every change; other full checks run on demand.

In both cases, a version tag builds and publishes the release, and a repository that deploys from
its main branch may run its deployment jobs on every push to it. Further triggers, such as a nightly
schedule, are the repository's own choice.

## Why

A local run is there at once and costs nothing. A runner adds a fresh checkout: on every change it
catches what a local setup hid, while running only on tags and updates saves CI minutes where they
are a limited allowance and still checks the branches nobody sits at.

## Example

A public repository keeps `every-change`, since its minutes are free and contributors' pull requests
get checked on a clean machine. A private one with a small allowance sets `releases-and-updates`.
