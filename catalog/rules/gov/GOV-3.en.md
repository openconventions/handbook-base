+++
id = "GOV-3"
pack = "governance"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Hand-overs between people are written down"
short = "When a person leaves a role, a written hand-over passes on knowledge, access and open tasks, and old access is revoked."
+++

## Rule

When a person leaves a role or hands it to someone else, write a hand-over before they go:

- what the role does, and where its documents, templates and records are;
- every access the role needs, such as accounts, entries in the secret store, keys and cards, and
  how the successor gets their own;
- open tasks with their state, dates and the people or organisations involved, by role;
- what the person knows that is written down nowhere else.

The successor, or the role that the organisation names for it, receives the hand-over and
confirms it. Give the successor access of their own instead of passing on passwords. Revoke the
leaving person's access when they leave the role, change shared secrets they knew (see SEC-1), and
update the roster (see GOV-2).

## Why

Knowledge leaves with the person, and access that nobody revokes stays open for years. A written
hand-over lets the successor start without guessing.

## Example

The school's IT coordinator moves to another school at the end of the year. Her hand-over lists
the admin accounts, where the inventory of devices lives, the order for new laptops that is still
open and whom to call at the supplier. The head's office creates admin accounts for her successor,
removes hers on her last day and changes the password of the shared printer account.
