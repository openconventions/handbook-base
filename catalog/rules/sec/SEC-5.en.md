+++
id = "SEC-5"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "New uses of personal data are written down first"
short = "Before personal data is collected, passed on or used anew, its purpose, access, flow and deletion are written down."
+++

## Rule

Before you build or set up a change that collects new personal data, passes it to new recipients,
such as another service or provider, or uses it for a new purpose, write down which data, for
what, who has access, where it flows and when it is deleted. Put it to the operator or to whoever
decides for the organisation (WORK-2), and keep it in the privacy documentation where the
repository has one. IDs and hashes do not count as anonymous by default.

## Why

Privacy notices, processing agreements and retention periods have to match what really happens.
That only works if a change to the data flow is noticed before it goes live, not at the next
request or audit.

## Example

The club wants its sign-up form for the summer camp to add every entry to its newsletter service.
Before building it, the agent writes: "Name and mail address of the parent; for camp information;
the board and the newsletter service; deleted one month after the camp." The board decides, and
the note goes into `docs/privacy.md` together with the change to the privacy notice.
