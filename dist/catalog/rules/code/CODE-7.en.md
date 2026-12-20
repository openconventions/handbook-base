+++
id = "CODE-7"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Simple and explicit"
short = "Reuse what exists, keep code small and explicit, prefer existing tools; comments say why."
+++

## Rule

Read what exists first and reuse it. Write small, explicit code instead of clever abstraction,
and add an abstraction, a switch or a layer only with its second concrete use. Prefer what the
platform, the framework or an existing tool already does over machinery of your own, and add no
new gates or frameworks without need. Keep protections for security, data integrity and recovery
until their purpose is understood and a safe replacement exists.

Comments explain why, such as domain logic, a constraint or a link to an issue or a decision,
never what. Fix a workaround or track it where the repository tracks work; a comment that
explains or justifies it replaces neither. Agents take what is in the repository as a model, so
patterns that should not spread do not belong in it.

## Why

Code is read far more often than written, by people and by agents. What is not there needs no
understanding, and every piece of custom machinery has to be understood, updated and repaired
later, usually on a bad day. Agents copy existing patterns together with their workarounds, and a
comment "there is no other way" reads to the next agent as permission to do the same.

## Example

`# The payment API rejects batches over 100 items (issue 42).` says why the loop splits the list;
`# loop over the items` says nothing the code does not.
