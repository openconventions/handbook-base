+++
id = "WORK-1"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Small steps with a short plan"
short = "Anything beyond a small fix starts with a short plan the operator confirms; one topic per run."
+++

## Rule

Before anything larger than a small fix, write a short plan in a few lines: goal, affected
places, steps and edge cases. Start once the operator has confirmed it. Give every run one topic
and end it in a working state, with the checks green. Cut a large undertaking into steps that are
looked at one after another.

A repository with a planning procedure of its own, such as a specification for every larger feature,
uses that instead of a plan in the chat. Otherwise, do not keep the plan as a document of its own.
What lasts goes into the work itself, its documentation and the commit messages.

## Why

A short plan takes a minute and saves the rework when a misunderstanding only shows up at the end.
Small deliveries can be looked at; large ones can only be waved through.

## Example

Asked to add online sign-up to the club's summer camp page, the agent first writes: "Goal: a form
on `camp.md` that sends entries to the board's address. Places: the page, the form handler, the
privacy notice. Steps: form, handler, notice, test. Edge case: a full camp." The operator replies
"yes, without waiting list for now", and only then does the work start.
