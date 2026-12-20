+++
id = "CODE-2"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Tools and dependencies are pinned"
short = "Tools and dependencies are pinned exactly and committed; every update is a change of its own."
+++

## Rule

Pin the toolchain and the dependencies exactly and commit the pins: the lockfiles of the package
managers and of the tool environment (CODE-9), and the version of the package manager itself.
Version ranges in a manifest are fine where a committed lockfile fixes the exact version. State
each version in one place; a second statement next to it, such as a version file for one
language beside the environment's lockfile, soon disagrees.

Add or update dependencies, tool inputs and images on purpose, as a change of their own, never as
a by-product of another change.

## Why

The same commit builds the same today, tomorrow and on every machine. An update that comes alone
can be reviewed, bisected and reverted alone.

## Example

The repository commits `flake.lock`, `pnpm-lock.yaml` and `Cargo.lock`, and `package.json` names
the package manager in its field `packageManager`. Node.js comes from the environment's lockfile,
so there is no `.nvmrc`. A fix that needs a newer library goes in two commits: first the update,
then the fix.
