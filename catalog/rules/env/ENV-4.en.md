+++
id = "ENV-4"
pack = "ops"
level = "SHOULD"
applies_to = { kind = ["infra", "code"], visibility = ["all"] }
revision = 2
status = "active"
title = "Know the way back before a rollout"
short = "Before a rollout, know the way back and what a rollback cannot undo; a migration starts from a fresh backup."
+++

## Rule

Before you roll out a version, know which version ran before, how to get back to it and whether
the data goes along (see CODE-10). A rollout that migrates or reshapes stored data starts from a
backup of that data taken right before it.

Rolling back a package, an image or a configuration does not revert a change to the data; that is
what the backup is for. Describe the procedure, such as rollback, restore and how long logs are
kept, per service where the hosts are recorded (see ENV-2): in the repository that owns them, or,
where a provider runs them, in the repository that deploys the service; what concerns only one
application, such as its migrations, goes into that application's operations documentation.

## Why

In an incident there is no time to look for a way back first. Whoever knows beforehand what a
rollback cannot do does not rely on it where it does not help. The nightly backup can be almost a
day old, and whatever people entered since then is lost if a migration fails without a fresh one.

## Example

Before the update of the booking app to `v2.0.0`, which migrates its database, the operator
notes that `v1.9.3` runs, takes a backup of the database, rolls out and checks the app. When the
migration fails, rolling back to `v1.9.3` and restoring that backup brings back exactly the state
before the update.
