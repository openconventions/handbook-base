+++
id = "CODE-9"
pack = "software"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "One declared environment for the tools"
short = "A repository's tools come from one declared, pinned environment that local work and CI share."
+++

## Rule

Declare every tool that a command of the repository calls, such as runtimes, compilers, linters and
script interpreters, in one environment that is part of the repository and pinned by its lockfile
(CODE-2). Name the platforms it works on in the environment itself and test those. Nothing besides
that environment and what it needs to start is expected on the machine, and local work and CI enter
the same environment.

Containers remain for services and for the images that are delivered, and an image build names its
target platform. Scripts run inside the environment or load their pinned tools themselves. Keep line
endings LF, and never let two file names differ only in case.

## Why

A tool that is only installed globally works on one machine and is missing on the next, often an
agent's or the CI's. An image built on an ARM machine without a named platform does not start on an
x86 server. Line endings that change between systems break scripts and diffs, and names that differ
only in case collide on macOS and Windows.

## Example

The repository describes its environment in a Dev Container or in a version manager's file with a
committed lockfile. Whoever clones it enters the environment and runs the check gate; CI does the
same.
