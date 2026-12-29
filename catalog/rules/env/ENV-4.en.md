+++
id = "ENV-4"
pack = "ops"
level = "SHOULD"
applies_to = { kind = ["infra", "code"], visibility = ["all"] }
revision = 4
status = "active"
title = "Know the way back before a rollout"
short = "Before a rollout, know the way back and back up data; one copy is out of the host's reach, and restoring is rehearsed."
+++

## Rule

Before you roll out a version, know which version ran before, how to get back to it and whether the
data goes along. A new version of a service that stores data is rolled out from a backup taken right
before it, also when it brings no migration.

Rolling back a package, an image or a configuration does not revert a change to the data; that is
what the backup is for. Describe rollback, restore and how long backups and logs are kept, per
service where the hosts are recorded (ENV-2) or, where a provider runs them, in the repository that
deploys the service.

A backup counts only if it survives the host and can be restored:

- One copy lies where the host it comes from can neither delete nor overwrite it, such as in a store
  that only takes new data.
- Restoring is rehearsed at least once a year, and the date is written down.
- Someone gets an alert when a backup does not happen, not only when one reports an error.

## Why

In an incident there is no time to look for a way back first. The nightly backup can be almost a day
old, and whatever people entered since then is lost without a fresh one. Whoever takes over a host,
or a mistake on it, can also delete the backups it can reach, and one that nobody has ever restored
may turn out to be none.

## Example

Before the update of the booking app to `v2.0.0`, the operator notes that `v1.9.3` runs, takes a
backup of the database, rolls out and checks the app. When it fails, rolling back to `v1.9.3` and
restoring that backup brings back exactly the state before the update.
