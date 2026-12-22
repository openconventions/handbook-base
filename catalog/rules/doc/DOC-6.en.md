+++
id = "DOC-6"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "The README says what, why and how to start"
short = "The README says what the repository is and why, shows how to get started and links the documentation."
+++

## Rule

Start the README with what the repository is and why it exists, show how to get started with the
three or four most important commands or steps, and link the rest of the documentation. Once there
is a `docs/` folder, `docs/README.md` is its overview and opens with a table such as "I want to …"
or "What lives where".

A larger repository adds what it holds, as a table or short list that links each part; its folders,
with one line each; and at most five ground rules, the last of which sends agents to `AGENTS.md`.
This is a guide, not a form: parts without content drop out.

## Why

The README is the first page that people and agents open. If it says what the repository is and how
to get going, nobody has to ask.

## Example

The README of the club's `website` repository says in one sentence that it holds the club's public
website, shows how to preview a page and publish a change, and links to `docs/README.md`, whose
table starts with "I want to add an event".
