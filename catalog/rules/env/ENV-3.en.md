+++
id = "ENV-3"
pack = "ops"
level = "SHOULD"
applies_to = { kind = ["infra", "code"], visibility = ["all"] }
revision = 3
status = "active"
title = "Outside production: no real data, nothing public by accident"
short = "Outside production no real personal data and no real mail; staging is protected and not indexed, cookies are host-only."
+++

## Rule

For repositories that run or deploy a service:

- Keep real personal data out of every stage but production: development, tests, CI, previews and
  staging use invented data (SEC-2), never an unfiltered copy of production. What people enter
  outside production anyway is treated like production data.
- Staging sends no mail or other message to real recipients; it delivers everything to a test
  mailbox or to the organisation's own addresses.
- Staging answers every request with `X-Robots-Tag: noindex` and stands behind an access protection,
  unless it is public on purpose.
- A service is reachable from outside only by a decision recorded where the hosts are recorded
  (ENV-2), and a private one only behind a login.
- Login cookies are host-only, without a `Domain` attribute. A single sign-on chosen on purpose may
  share one across the domain; the record of the hosts says so.

## Why

An invoice, a reminder or an indexed test page that reaches real people cannot be taken back. A
service reachable from the internet gets automated attacks sooner or later, so the list of exposed
ones stays short and known. Host-only cookies keep one service from seeing another one's session on
the shared domain.

## Example

On staging, the club's booking page asks for a password that the board knows, its members are
invented and live at `example.com`, and every confirmation ends up in one test mailbox.
