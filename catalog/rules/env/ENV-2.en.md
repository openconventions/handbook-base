+++
id = "ENV-2"
pack = "ops"
level = "SHOULD"
applies_to = { kind = ["infra", "code"], visibility = ["all"] }
revision = 2
status = "active"
title = "Addresses name the service; one repository owns the hosts"
short = "Addresses name the service, never its host; one repository or the hosting provider keeps hosts, DNS and backups."
+++

## Rule

For repositories that run or deploy a service:

- Give every service that people reach by name an address of its own, named after what it does or
  the application it runs, never after the host it runs on: `<service>.example.com`. The service
  keeps its name in every stage, and an address outside production shows its stage, such as
  `<service>.staging.example.com`.
- Keep hosts, DNS, certificates and backups in one repository, such as `infra`. It records which
  host runs which service, and it holds how each service is configured, updated and recovered.
  Where a provider runs the hosts, such as a hosting company or another organisation, the
  provider's records take the place of that repository: the repository that deploys the service
  names the provider, what it runs there and how the organisation asks for a change.

Deploying and changing a running system stay operator work (see AGT-4).

## Why

An address that names the service says what it is, and the service can move to another host
without anyone changing a bookmark, a setting or a link. One repository that holds the whole truth
about the hosts leaves nobody searching for where a record or a certificate comes from.

## Example

The member area of a club lives at `members.example.org` and its staging at
`members.staging.example.org`, which one wildcard record and one certificate cover. When the old
server is replaced, the repository `infra` moves the service and changes one DNS record; the
address stays. Example Co's shop runs on the servers of a hosting company: the `shop` repository
names the company, the services it runs and the ticket address for changes.
