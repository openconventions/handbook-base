+++
id = "OSS-2"
pack = "oss"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["public"] }
revision = 1
status = "active"
extensible = true
title = "Contributing guide and code of conduct"
short = "A public repository has a contributing guide, a code of conduct with a contact, and names where to get support."
+++

## Rule

Give a public repository:

- a contributing guide, `CONTRIBUTING.md`, that says how to set up the repository, run the check
  gate (see CODE-1) and propose a change, what a change needs to be accepted, and how releases
  are made (see REL-3);
- a code of conduct, `CODE_OF_CONDUCT.md`, with a contact for reports that is not the person
  reported and that answers;
- a named place for questions and support, such as a forum, discussions or a mail address, so
  that issues stay for bugs and planned work.

Link all three from the README.

## Why

A contributor who knows the steps and the bar for acceptance sends a change that can be merged,
and the maintainers do not explain the same things in every pull request. A code of conduct only
protects people when they know whom to tell. A named support channel keeps questions out of the
issue tracker and gets them answered.

## Example

A public repository of a school adopts the
[Contributor Covenant 3.0](https://www.contributor-covenant.org/version/3/0/code_of_conduct/) and
names `conduct@example.org`, read by two teachers. Its README says: questions go to the
discussions, bugs to the issues.
