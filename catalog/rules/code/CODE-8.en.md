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

Take what several repositories share, such as the handbook, the brand or a shared configuration, as
a versioned release of the repository that makes it. Copy the release into the repository
(vendoring) and commit it together with the record of its version and origin. Let the checks verify
the copy against the release's manifest, and update it on purpose, like any other dependency
(DEP-1). A repository that needs only some files of a release may vendor those, with the manifest,
when the record of its origin names the selection.

Never edit the copy by hand; a change goes to the source repository and arrives with its next
release. Code, builds and deployments read the shared files from inside the repository, never from a
neighbouring folder, a private source or the network at build time. What must live at a fixed
address, such as an icon a page serves, is copied into the output by the build; a file derived from
a release may be committed when the checks prove that it matches (CODE-6). A public repository
vendors only what may be public, so never a private handbook.

## Why

Containers, CI and deployments need no access to another, perhaps private, repository. Version, lock
and manifest make every state traceable, and a check that works without network or credentials fails
on manual edits or stray files.

## Example

The `website` and the `app` of a school use its brand. Each holds release `v3.0.0` of it in
`external/brand/`, with its manifest and a line that names the source. When the brand gets a new
colour, both take over `v3.1.0`, each when it suits.
