+++
id = "CI-2"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Workflows are lean and least-privileged"
short = "CI jobs have time limits and read-only rights; actions are pinned by commit, credentials are not kept."
+++

## Rule

Build every CI workflow so that:

- every job has a time limit, and a newer run for the same branch or tag cancels an older one,
  except a release, which always runs to the end;
- it gets its tools from the same declared environment as a local run (CODE-9) and runs a matrix
  only with a reason;
- its token can only read by default; write rights go only to jobs that run only for version tags,
  or to deployment jobs of the main branch in a protected environment;
- every third-party action and reusable workflow is pinned by its full commit hash, with the version
  as a comment;
- a checkout keeps no credentials, and a later step that needs access to the repository gets the
  token for that step only.

## Why

A hanging or duplicated run burns minutes that are then missing for releases. Broad rights turn
a compromised dependency or action into write access to the repository; a tag of an action can be
moved, its commit hash cannot. Credentials left in a checkout are readable by every later step.

## Example

The check of a pull request may read the repository and nothing else, and it is stopped after
fifteen minutes. Only the job that builds a release may write, and it runs only for a version tag.
