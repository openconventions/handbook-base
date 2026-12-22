+++
id = "ENV-4"
pack = "ops"
level = "SHOULD"
applies_to = { kind = ["infra", "code"], visibility = ["all"] }
revision = 3
status = "active"
title = "Know the way back before a rollout"
short = "Before a rollout, know the way back and what a rollback cannot undo; where data is stored, start from a fresh backup."
+++

## Rule

Before you roll out a version, know which version ran before, how to get back to it and whether the
data goes along. A new version of a service that stores data is rolled out from a backup taken right
before it, also when it brings no migration.

Rolling back a package, an image or a configuration does not revert a change to the data; that is
what the backup is for. Describe rollback, restore and how long backups and logs are kept, per
service where the hosts are recorded (ENV-2) or, where a provider runs them, in the repository that
deploys the service.

## Why

In an incident there is no time to look for a way back first. The nightly backup can be almost a day
old, and whatever people entered since then is lost without a fresh one.

## Example

Before the update of the booking app to `v2.0.0`, the operator notes that `v1.9.3` runs, takes a
backup of the database, rolls out and checks the app. When it fails, rolling back to `v1.9.3` and
restoring that backup brings back exactly the state before the update.
