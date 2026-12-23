+++
id = "REPO-5"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Moving a repository to another organisation"
short = "When a repository moves to another organisation, its handbook, access, private material and mentions move along."
+++

## Rule

When a repository moves into the organisation or out of it into another, do this in the same round
as the transfer itself:

- The repository pins the new organisation's handbook release and uses the shared configuration of
  that release. `AGENTS.md` and its deviations fit the new handbook, and the checks pass.
- The new organisation's services, such as its update service, get access, and the old ones lose it.
  Whoever manages the platform changes its settings.
- The local clone and its private material move to the places that the new handbook names for them
  (REPO-1, SEC-4).
- Both handbooks and the neighbouring repositories name the repository under its new organisation or
  not at all.
- Remotes, configuration, workflows and links use the new address; the platform's forwarding of the
  old one is not permanent.

## Why

A half move is worse than none: the repository follows the wrong organisation's rules, its updates
stop, and people and agents read lists that are no longer true. A forwarding address hides what
still points to the old one, and whoever registers the old name later serves their own files to
everything that still uses it.

## Example

The `app` repository moves from Example Co to the club that uses it. In one change it pins the
club's handbook release; the club's services get access, the clone moves to the club's workspace,
and both handbooks correct their mention of it.
