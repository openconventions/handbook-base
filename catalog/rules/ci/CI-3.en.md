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

Let the update service (see DEP-2) merge only after the whole check gate ran green on its branch.
Every workflow that runs for the service's branches runs the gate itself, as one step whose
command is exactly `{{check_command}}`, or the repository's own gate command (CODE-1), optionally
prefixed by entering the declared environment (see CODE-9):

- Setup, such as installing dependencies or setting variables, goes into separate steps before
  it.
- Neither the job nor the step has a condition, lets a failure pass or uses a shell of its own,
  and the workflow has no filter on changed paths.
- The workflow gets no secrets and no write rights; only jobs that run only for version tags may
  have them (see CI-2).

## Why

The service's branches run code that nobody in the organisation wrote. A branch-name filter is no
access control, since whoever can push can create such a branch, so a run there must not hold
anything worth stealing. The service cannot tell whether a green check covered everything, and it
counts a skipped check as green; only one unconditional step with the whole gate makes green mean
checked.

## Example

In the reference setup with GitHub Actions and Renovate:

```yaml
on:
  workflow_dispatch:
  push:
    branches: ['renovate/**']
permissions:
  contents: read
concurrency:
  group: check-${{ github.ref }}
  cancel-in-progress: true
jobs:
  check:
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@<40-character SHA> # v4.2.2
        with:
          persist-credentials: false
      - uses: cachix/install-nix-action@<40-character SHA> # v31
      - run: nix develop --command npm ci
      - run: nix develop --command {{check_command}}
```
