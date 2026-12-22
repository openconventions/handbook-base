+++
id = "CODE-8"
pack = "software"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "Shared parts arrive as vendored releases"
short = "Shared parts arrive as versioned releases, committed, checked against their manifest and never edited in place."
+++

## Rule

Take what several repositories share, such as the handbook, the brand or a shared configuration,
as a versioned release of the repository that makes it. Copy the release into the repository
(vendoring) and commit it together with the record of its version and origin. Let the checks
verify the copy against the release's manifest, and update it on purpose, like any other
dependency (DEP-1). A repository that needs only some files of a release may vendor those, with the
manifest, when the record of its origin names the selection, such as `includePaths` of vendir; the
checks then verify the copy as that selection.

Never edit the copy by hand; a change goes to the source repository and arrives with its next
release. Code, builds and deployments read the shared files from inside the repository: nothing
loads them from a neighbouring folder, a private source or the network at build time. What must live
at a fixed address, such as an icon a page serves, is copied into the output by the build; a file
derived from a release may be committed when the checks prove that it matches (CODE-6). A public
repository vendors only what may be public, so never a private handbook.

## Why

Builds become hermetic: containers, CI and deployments need no access to another, perhaps
private, repository, because everything lives in the repository itself; only updating needs that
access. Version, lock and manifest make every state traceable, and a verifier that works without
network or credentials fails on manual edits or stray files.

## Example

In the reference setup, vendir fetches the `dist/` of a release tag into `external/<repo>/`, and
the repository commits `vendir.yml`, `vendir.lock.yml` and the files. The check gate verifies
them against `manifest.json`, formatters and linters skip `external/`, and the update service
proposes new releases. Code reads the files by path or an import alias such as `#brand/*`, never
as a `file:` dependency. The folder is not called `vendor/`, which would switch Go into its
vendor mode.

```yaml
apiVersion: vendir.k14s.io/v1alpha1
kind: Config
directories:
  - path: external/brand
    contents:
      - path: .
        git:
          url: https://git.example.com/example-co/brand.git
          ref: v3.0.0
        lazy: true
        includePaths:
          - dist/**/*
        newRootPath: dist
```
