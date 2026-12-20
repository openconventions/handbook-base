+++
id = "SEC-3"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Building needs no private access"
short = "Builds, checks and CI need no access to private repositories; no personal access tokens in repositories or images."
+++

## Rule

Building a repository, running its checks and its CI need no access to private repositories or
other private sources: what several repositories share arrives as a vendored release (CODE-8).
Only whoever updates such a shared state needs access, with a credential of their own:

| Who | Credential |
| --- | --- |
| People | their own key or the login of their platform account |
| An update service | a short-lived token limited to the organisation (DEP-3) |

Keep personal access tokens out of repositories, configuration files, images and build stores. A
machine that pulls private images or packages uses a read-only credential per organisation; where
a registry offers only tokens for a whole account, the repository that runs the machine records
the token, what it can read and why as a deviation. A build-time fetch from a private source is a
deviation with its reason, and the checks then use a fixture instead.

## Why

Every place where a build has to log in is one more secret to maintain, rotate and protect. This
leaves the people who update, the update service and a machine's read access to its images, and
none of them puts a long-lived token into a repository.

## Example

In the reference setup, vendir fetches the handbook release into `external/handbook/`, and a
person updates it over HTTPS after `gh auth setup-git`. Renovate runs as a GitHub App whose token
lasts one hour and covers only the organisation's repositories.
