+++
id = "DEP-3"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "The update service has narrow, short-lived rights"
short = "The update service acts as the organisation's own identity, with narrow rights and tokens that expire soon."
+++

## Rule

Run the update service as an identity of the organisation, never with a person's account or personal
token. Give it access only to the repositories it updates and only the permissions it needs there,
through tokens that expire within hours. Keep its keys like every other secret (SEC-1), and record
which service it is, its settings, where its keys live and who manages it.

When one installation serves several organisations, only the operation is shared: each organisation
has its own identity, key, token and cache, and no run reads or writes another organisation's
repositories.

## Why

The service writes to every repository it reaches. A leaked long-lived or personal token opens
everything its owner can reach, for as long as nobody notices; a narrow token that expires soon
limits both what it opens and for how long.

## Example

The club uses the update service that its platform runs, switched on for its three repositories. A
note in the handbook says so and names the role that manages it.
