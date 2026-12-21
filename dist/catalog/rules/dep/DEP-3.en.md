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

Run the update service as an identity of the organisation, never with a person's account or
personal token. Give it access only to the repositories it updates and only the permissions it
needs there, through tokens that expire within hours. Keep its keys like every other secret
(SEC-1), and describe its operation, such as version, schedule and where its keys live, in a
repository like any other service; for a service that a provider runs, record which one it is, its
settings and who in the organisation manages it.

When one installation serves several organisations, only the operation is shared: each
organisation has its own identity, key, token and cache, and no run reads or writes another
organisation's repositories.

## Why

The service writes to every repository it reaches. A leaked long-lived or personal token opens
everything its owner can reach, for as long as nobody notices; a narrow token that expires
soon limits both what it opens and for how long. Separate identities keep organisations apart
where it counts: in what each run may read and write.

## Example

In the reference setup, Renovate runs self-hosted, hourly, as a GitHub App of the organisation
that is installed on its repositories only; each run gets an installation token that lasts one
hour. The host's configuration lives in `infra`, and the App's private key in the secret store. A
second organisation on the same host has a second App. A hosted service such as Dependabot meets
the rule as well.
