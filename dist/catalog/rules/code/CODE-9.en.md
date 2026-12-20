+++
id = "CODE-9"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "One declared environment for the tools"
short = "A repository's tools come from one declared, pinned environment that local work and CI share."
+++

## Rule

Declare every tool that a command of the repository calls, such as runtimes, compilers, linters and
script interpreters, in one environment that is part of the repository and pinned by its lockfile
(CODE-2). Name the platforms it works on in the environment itself and test those; a repository that
only makes sense on one platform, such as a host configuration, says so as a deviation. Nothing
besides that environment and what it needs to start is expected on the machine, and local work and
CI enter the same environment.

Containers remain for services and for the images that are delivered, and an image build names its
target platform. Scripts run inside the environment or load their pinned tools themselves. Keep line
endings LF, and never let two file names differ only in case.

## Why

One place says what a repository is built with, and locally, in CI and in production the same comes
out. A tool that is only installed globally works on one machine and is missing on the next, often
an agent's or the CI's. An image built on an ARM machine without a named platform does not start on
an x86 server. Line endings that change between systems break scripts and diffs, and names that
differ only in case collide on the file systems of macOS and Windows.

## Example

In the reference setup, `flake.nix` declares a Nix dev shell for `x86_64-linux` and
`aarch64-darwin`, `flake.lock` is committed, and direnv enters the shell through a committed
`.envrc` with `use flake`; CI runs the check gate through `nix develop --command`. Dev
Containers or mise with a committed lockfile are alternatives. Images are built with
`docker build --platform linux/amd64`, and `.gitattributes` holds `* text=auto eol=lf`.
