+++
id = "REPO-5"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Moving a repository to another organisation"
short = "When a repository moves to another organisation, its handbook, access, private material and mentions move along."
+++

## Rule

When a repository moves into the organisation or out of it into another, do the following in the
same round as the transfer itself:

- The repository pins the new organisation's handbook release and uses the shared configuration
  of that release, such as the update service's preset, in the same version. `AGENTS.md` and its
  deviations fit the new handbook, and the checks pass.
- The update service of the new organisation gets access to the repository, and the old one loses
  it. Settings of the platform, such as the transfer or an app's access, are changed by the
  operator or on the operator's instruction.
- The local clone and its private material move to the places that the new organisation's
  handbook names for them (REPO-1, SEC-4).
- Lists, examples and references in both handbooks and in the neighbouring repositories name the
  repository under its new organisation or not at all; what the other organisation's handbook
  says is changed in that repository (DOC-9).
- Remotes, configuration, workflows and links use the new address; a forwarding address that the
  platform keeps for the old one is not permanent.

## Why

A half move is worse than none: the repository follows the wrong organisation's rules, its updates
stop, and people and agents read lists that are no longer true. A forwarding address hides until
it ends what still points to the old one, and whoever registers the old name, as after an
organisation renames itself, serves their own files to every source that still uses it, such as
a vendored release in `vendir.yml`.

## Example

The `app` repository moves from Example Co to the club that uses it. In one pull request it pins
the club's handbook release; the club's update service gets access, the clone moves to the club's
workspace, and both handbooks drop or correct their mention of it.
