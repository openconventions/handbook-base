+++
id = "REL-3"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Releasing works without CI"
short = "Whatever is released has a documented local path that gives the same result as CI."
+++

## Rule

Give everything you release a documented way to build and publish it from a local checkout that
gives the same result as CI: the same version, the same files, the same release notes. Write that
path in `CONTRIBUTING.md` or the README, and keep it working when the CI workflow changes.

If CI is down or its allowance is used up, automatic merges wait. A person may then take over an
update by running the whole check gate locally (see CODE-1); a missing or failed check is never a
reason to merge.

## Why

A release must still be possible when the CI service is disturbed or its minutes are used up, and
no change may reach the main branch unchecked because the usual check did not run. Pinned tools
(see CODE-2) make the local result match the one from CI.

## Example

In the reference setup, the release path in `CONTRIBUTING.md` reads: run `scripts/check`, create
the tag with `git tag -a v1.4.0`, push it, and create the release with
`gh release create v1.4.0 --verify-tag --notes-file -`, fed with the version's section of the
changelog. The workflow for version tags runs the same steps.
