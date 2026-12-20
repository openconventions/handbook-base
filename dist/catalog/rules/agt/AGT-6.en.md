+++
id = "AGT-6"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "A hand-over says what was and was not checked"
short = "A hand-over names the changes, the checks with their results, what was not checked, risks and open questions."
+++

## Rule

At the end of a task, report:

- what changed;
- which checks ran, with which result, on which state;
- what was not checked;
- open risks and assumptions nobody has confirmed;
- open questions;
- the state you leave behind, such as the working tree, branches and running services.

## Why

Planning and doing often happen in separate sessions or by different people. A complete hand-over
lets the operator decide within a minute whether to accept, ask or check again. What was not
checked must be said, or it counts as checked.

## Example

"Changed the date format of the event list. `scripts/check` is green on commit `3f2a91c`. Not
checked: the printed programme, which has no test. Assumption: every event has a start time.
Open: should past events stay on the page? The work is committed on `fix/date-format`, not
pushed."
