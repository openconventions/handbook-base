+++
id = "AGT-9"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "A correction becomes a check"
short = "A correction ends in a check or a safer interface where possible; prose only where judgement is needed."
+++

## Rule

When the operator corrects an agent, end the fix where possible in a check that finds the mistake
by machine, such as a lint rule, a type or a test, or in an interface that makes the mistake
impossible. Add text to `AGENTS.md`, `.agents/` or a skill only where judgement is needed, and
keep it short. The hand-over (AGT-6) names the new check.

Before a single correction becomes a general rule, check its context: does it hold only for this
case, this file or this phase? If in doubt, ask the operator instead of generalising.

## Why

A rule in prose holds only while someone reads it; a check holds on every run, and an interface
that does not allow the mistake needs neither. Agents also tend to take a single correction as a
lasting law and bend everything after it to fit.

## Example

An agent writes a time without a time zone into the event schedule. Instead of a sentence "always
with time zone" in `AGENTS.md`, the schedule gets a type that accepts only times with a zone and a
test for the change to summer time. The hand-over names both.
