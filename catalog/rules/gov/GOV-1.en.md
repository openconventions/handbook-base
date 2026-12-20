+++
id = "GOV-1"
pack = "governance"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Minutes record decisions and tasks"
short = "Minutes record the date, who took part by role, each decision and each task with its owner role and due date."
+++

## Rule

Keep minutes of every meeting that decides something, such as a board, a team, a staff meeting or
a general meeting. Minutes record:

- the date, and who took part, by role (chair, minute taker, members present and absent);
- each decision in one sentence, as it was taken, with the result of the vote where the statutes
  or the law ask for it;
- each task with the role that owns it and its due date.

Record the discussion only as far as a reader needs it to understand a decision. A decision that
is costly to reverse also gets its record, and the minutes and the record link to each other (see
DOC-7). Share the minutes with the participants and keep them where the organisation keeps its
records.

## Why

What is not written down is forgotten or remembered differently. Minutes show later what was
decided and by whom, and a task with an owner and a date gets done.

## Example

```markdown
# Board meeting, 2026-11-12

Present: chair, treasurer, secretary (minutes), youth officer. Absent: deputy chair.

## Decisions

- The annual fee rises to 60 EUR from 2027 (4 in favour, 0 against).
  Record: docs/decisions/0007-annual-fee-from-2027.md

## Tasks

- Treasurer: announce the new fee in the newsletter, by 2026-12-01.
```
