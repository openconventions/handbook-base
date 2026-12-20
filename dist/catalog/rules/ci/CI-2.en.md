+++
id = "CI-2"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Workflows are lean and least-privileged"
short = "CI jobs have time limits and read-only rights; actions are pinned by commit, credentials are not kept."
+++

## Rule

Build every CI workflow so that:

- every job has a time limit, and a newer run for the same branch or tag cancels an older one,
  except a release, which always runs to the end;
- it gets its tools from the same declared environment as a local run (see CODE-9), uses caches
  where they help and runs a matrix only with a reason;
- its token can only read by default; write rights go only to jobs that run only for version
  tags, such as building and publishing a release, or to deployment jobs of the main branch in a
  protected environment;
- every third-party action and reusable workflow is pinned by its full commit hash, with the
  version as a comment;
- a checkout keeps no credentials, and a later step that needs access to the repository gets the
  token for that step only.

## Why

A hanging or duplicated run burns minutes that are then missing for releases. Broad rights turn
a compromised dependency or action into write access to the repository; a tag of an action can be
moved, its commit hash cannot. Credentials left in a checkout are readable by every later step.

## Example

In GitHub Actions, the reference setup, a workflow sets `permissions: contents: read` at the top,
`timeout-minutes: 15` on each job and `concurrency` with `cancel-in-progress: true` (`false` for
releases), pins `actions/checkout@<40-character SHA> # v4.2.2`, and sets
`persist-credentials: false` on the checkout. A release step that runs `git fetch --tags` gets
`GH_TOKEN: ${{ github.token }}` and `gh` as Git's credential helper in its own `env:`.
