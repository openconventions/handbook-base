+++
id = "CODE-11"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 2
status = "active"
title = "Logs help and do not leak"
short = "Logs name the event and its severity, with an ID where entries belong together; never secrets or personal data."
+++

## Rule

Let every log entry name an event or an error code and its severity, and, where entries belong
together, an ID that ties them, such as the request or the job. Log IDs and hashes instead of
content, and never passwords, tokens, invitation links, user content or plain personal data such
as names and e-mail addresses (see SEC-1 and SEC-2). Decide how long logs are kept and who may
read them as part of operating the service.

## Why

A good log answers "what happened, to which record and when" without becoming a leak itself.
Logs end up in services, backups, tickets and the context of agents, where nobody thinks of
privacy any more.

## Example

```json
{"level": "warn", "event": "invite.expired", "request_id": "7f3c9a", "user_id": 4211}
```

The entry says which invitation expired for which account, but not the link or the address it
was sent to.
