+++
id = "WORK-1"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Small steps with a short plan"
short = "Anything beyond a small fix starts with a short plan that whoever gave the task confirms; one topic per run."
+++

## Rule

Before anything larger than a small fix, write a short plan in a few lines: goal, affected places,
steps and edge cases. Start once whoever gave you the task has confirmed it. Give every run one
topic and end it in a working state, with the checks green. Cut a large undertaking into steps that
are looked at one after another.

A repository with a planning procedure of its own uses that instead. Otherwise, do not keep the plan
as a document of its own; what lasts goes into the work itself, its documentation and the commit
messages.

## Why

A short plan takes a minute and saves the rework when a misunderstanding only shows up at the end.
Small deliveries can be looked at; large ones can only be waved through.

## Example

Asked to add online sign-up to the page of the club's summer camp, you first write: "Goal: a form
that sends entries to the board's address. Places: the page, the privacy notice. Steps: form,
notice, test. Edge case: a full camp." The board replies "yes, without waiting list for now", and
only then does the work start.
