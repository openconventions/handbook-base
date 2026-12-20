+++
id = "CODE-5"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Tests check behaviour"
short = "Tests check behaviour at the cheapest level that proves it; security-relevant code also tests its failure paths."
+++

## Rule

Test behaviour, not implementation, at the cheapest level that proves it: a unit test before an
integration test before an end-to-end test. Breadth, such as permissions, edge cases and the
separation of tenants, belongs in unit and integration tests; end-to-end tests cover the few main
flows.

Security-relevant code, such as sign-in, permissions, parsers, uploads and anything that reaches
a host or moves money, also tests its failure paths. A fixed bug gets a test that shows it. Add a
permanent test only where it guards against a realistic regression: a test that only repeats
configuration values protects nothing, and coverage is not a goal in itself.

## Why

A few tests in the right places find more than many in the wrong ones, and every test has to be
maintained. The costly mistakes in access and data happen on the failure paths.

## Example

The permission check of `app` has unit tests for an allowed, a denied and a missing role, and the
separation of tenants is tested with two tenants. One end-to-end test signs in and opens the
dashboard.
