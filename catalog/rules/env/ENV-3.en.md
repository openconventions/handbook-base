+++
id = "ENV-3"
pack = "ops"
level = "SHOULD"
applies_to = { kind = ["infra", "code"], visibility = ["all"] }
revision = 2
status = "active"
title = "Outside production: no real data, nothing public by accident"
short = "Outside production no real personal data and no mail to real people; staging is not indexed, cookies are host-only."
+++

## Rule

For repositories that run or deploy a service:

- Keep real personal data out of every stage but production: development, tests, CI, previews
  and staging use invented data (see SEC-2), never an unfiltered copy of production. What people
  enter on a deliberately public staging page is treated like production data. Backups belong to
  production.
- Staging sends no mail or other message to real recipients; it delivers everything to a test
  mailbox or to the organisation's own addresses.
- Staging is never in a search index, and it is no more open than its production.
- A service is reachable from outside only by a decision recorded where the hosts are recorded
  (see ENV-2), in the repository that owns them or with their provider, and a private one only
  behind a login.
- Login cookies are host-only, without a `Domain` attribute. A single sign-on chosen on purpose may
  share one across the domain; the record of the hosts says so.

## Why

Staging is checked less than production, and an invoice, a reminder or an indexed test page that
reaches real people cannot be taken back. A service reachable from the internet is probed within
hours, so the list of exposed ones stays short and known. Host-only cookies keep one service from
seeing another one's session on the shared domain.

## Example

In the reference setup, staging relays all mail to a catch-all such as Mailpit and sends
`X-Robots-Tag: noindex` on every response. Its demo teams are invented, with addresses at
`example.com`.
