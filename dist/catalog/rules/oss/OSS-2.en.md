+++
id = "OSS-2"
pack = "oss"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["public"] }
revision = 3
status = "active"
title = "Contributing guide and code of conduct"
short = "A public repository says how to contribute and where questions go; with a community, how to report conduct."
+++

## Rule

Tell the people who find a public repository how to take part:

- Where it takes contributions, a contributing guide, `CONTRIBUTING.md`, says how to set up the
  repository, run the check gate (see CODE-1) and propose a change, and what a change needs to be
  accepted. It also says whether changes written with AI are welcome and what is expected of them. A
  repository that takes no contributions says so in its README.
- Where people beyond its maintainers take part, a code of conduct, `CODE_OF_CONDUCT.md`, says how
  to report a problem; an address that more than one person reads spares reporters from writing
  to the person they report.
- The README says where questions go; the issue tracker is a good default for a small project.

## Why

A contributor who knows the steps and the bar for acceptance sends a change that can be merged. A
code of conduct only protects people when they know whom to tell. A small project without outside
contributors gains nothing from these files but their upkeep.

## Example

A public repository of a school adopts the
[Contributor Covenant 3.0](https://www.contributor-covenant.org/version/3/0/code_of_conduct/) and
names `conduct@example.org`, read by two teachers. Its README says: questions go to the
discussions, bugs to the issues.
