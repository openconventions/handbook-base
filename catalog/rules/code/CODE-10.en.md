+++
id = "CODE-10"
pack = "software"
level = "SHOULD"
core = true
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 2
status = "active"
title = "Migrations and stored data"
short = "An applied migration is never changed; before data is reshaped, the way back is known."
+++

## Rule

For software with stored data, never change a migration that has been applied anywhere; follow it
with a new one. Before a change that reshapes or deletes data, settle that the old and the new
version of the program both cope with it (expand, switch, remove later) and how to get back: a
reverse migration, a backup or a fix forward. Records that the law requires to be kept unchanged,
such as invoices, are never altered by a migration, also not by one of a framework or a content
management system.

## Why

A migration changed after the fact runs differently on one machine than on another, and nobody
notices until the next update. Reverting the code does not revert a change to the data; whoever
settles this beforehand has a way back instead of a search when it fails.

## Example

To rename the column `name` to `full_name`, one release adds `full_name` and writes both, the
next one reads only `full_name`, and a later one drops `name`. A backup is taken before the
first step.
