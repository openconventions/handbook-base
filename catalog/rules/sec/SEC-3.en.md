+++
id = "SEC-3"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Building needs no private access"
short = "Builds, checks and CI need no access to private repositories; no personal access tokens in repositories or images."
+++

## Rule

Building a repository, running its checks and its CI need no access to private repositories or other
private sources: what several repositories share arrives as a vendored release, a copy inside the
repository. Only whoever updates such a copy needs access, with a credential of their own: people
with their own key or login, an update service with a short-lived token limited to the organisation.

Keep personal access tokens out of repositories, configuration files, images and build stores. A
machine that pulls private images or packages uses a read-only credential per organisation, the
narrowest the registry offers, and the repository that runs the machine notes what it can read. A
repository whose build must fetch from a private source explains that, and its checks use a fixture
instead.

## Why

Every place where a build has to log in is one more secret to maintain, rotate and protect.

## Example

The website uses the brand of the school. The brand's release lies as a copy in the repository, so
anyone who can read the website can also build it, without an account for the brand's repository.
