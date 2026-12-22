+++
id = "CI-3"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "The update service merges only after the whole gate"
short = "Updates merge by themselves only after `{{check_command}}` ran green as one unconditional step, without secrets."

[params.check_command]
description = "The command that runs a repository's whole check gate; a repository with another one names it in its repository.toml."
default = "scripts/check"
per_repository = true
+++

## Rule

Let the update service merge only after the whole check gate ran green on its branch. Every workflow
that runs for the service's branches runs the gate itself, as one step whose command is exactly
`{{check_command}}`, optionally prefixed by entering the declared environment (CODE-9):

- Setup, such as installing dependencies or setting variables, goes into separate steps before it.
- Neither the job nor the step has a condition, lets a failure pass or uses a shell of its own, and
  the workflow has no filter on changed paths.
- The workflow gets no secrets and no write rights; only jobs that run only for version tags may
  have them (CI-2).

## Why

The service's branches run code that nobody in the organisation wrote, so a run there must not hold
anything worth stealing. The service cannot tell whether a green check covered everything, and it
counts a skipped check as green; only one unconditional step with the whole gate makes green mean
checked.

## Example

The workflow has three steps: check out, install, `{{check_command}}`. A second workflow that checks
only changed pages does not run on the service's branches, because its skipped jobs would count as
green.
