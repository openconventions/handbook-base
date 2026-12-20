+++
id = "DOC-6"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "The README says what, why and how to start"
short = "The README says what the repository is and why, shows how to get started and links the documentation."
+++

## Rule

Start the README with what the repository is and why it exists, show how to get started with the
most important commands or steps, and link the rest of the documentation. Once there is a `docs/`
folder, `docs/README.md` is its overview and opens with a table such as "I want to …" or "What
lives where".

This structure has proven itself; it is a guide, not a form, and text, tone and further sections
may suit the repository:

| Part | Content |
| --- | --- |
| Head | The title, one sentence on what the repository is, one or two on why; optionally a line with the key facts |
| Getting started | The three or four most important commands or steps |
| Contents | What the repository holds or runs, as a table or a short list that links each part |
| Documentation | A link to `docs/README.md` and the most important pages |
| Structure | A tree of the folders with one line each |
| Ground rules | At most five points; the last one sends agents to `AGENTS.md` |

Parts without content drop out; a small repository gets by with head, getting started and
documentation.

## Why

The README is the first page that people and agents open. If it says what the repository is and
how to get going, nobody has to ask, and the overview in `docs/` leads on from there.

## Example

The README of the club's `website` repository says in one sentence that it holds the club's public
website, shows how to preview a page and publish a change, and links to `docs/README.md`, whose
table starts with "I want to add an event".
