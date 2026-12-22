+++
id = "REL-3"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Releasing works without CI"
short = "Whatever is released has a documented local path that gives the same result as CI."
+++

## Rule

Give everything you release a documented way to build and publish it from a local checkout that
gives the same result as CI: the same version, the same files, the same release notes. Write that
way down in `CONTRIBUTING.md` or the README, and keep it working when the CI workflow changes.

If CI is down or its allowance is used up, automatic merges wait. A person may then take over an
update by running the whole check gate locally; a missing or failed check is never a reason to
merge.

## Why

A release must still be possible when the CI service is disturbed or its minutes are used up, and no
change may reach the main branch unchecked because the usual check did not run.

## Example

The `CONTRIBUTING.md` lists five commands: run the check gate, set the tag, build the package,
upload it, and put the changelog section on the release page. The CI workflow for version tags runs
the same ones.
