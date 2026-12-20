+++
id = "SEC-2"
pack = "core"
level = "MUST"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
core = true
title = "No non-public personal data or runtime state in repositories"
short = "Personal data not meant for publication, runtime state, backups and dumps stay out of repositories and their history."
+++

## Rule

Do not commit personal data that is not meant for publication, such as lists of members or
customers, exports, filled-in forms or contact details taken from records, nor runtime state,
backups or database dumps. Do not write them into build outputs, stores that other users of a
machine can read, or kept logs either. Use invented or generated data for tests, seeds, templates
and examples, with reserved domains such as `example.com`. Secrets are covered by SEC-1.

What the organisation publishes on a legal basis stays allowed: the imprint, the names of authors
and copyright holders, credits, and photos and names with consent (see PUB-2). A data repository
may hold pseudonymised data as DATA-2 describes; identifiable raw data stays outside it.

## Why

Every clone copies the whole history, and a removed file stays in every copy made before. Build
stores are often readable by every user of a machine. A person's data cannot be called back once
it has spread.

## Example

The application keeps its database in `data/`, which `.gitignore` lists, and its tests create a
fresh one from generated fixtures. The template for the membership form is filled in with
`jane.doe@example.com`; the real forms stay in the club's member records, while the imprint on the
website names the board as the law requires. In the reference setup, the build passes no member
export into the Nix store, which every user of the machine can read.
