+++
id = "DEP-1"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "Automated dependency updates"
short = "An automated service proposes updates for everything that is pinned; the security alerts of the platform stay on."
+++

## Rule

Let an automated service propose updates, as pull or merge requests, for everything that is pinned
(CODE-2): packages and lockfiles, and also CI actions, container images and vendored releases. It
proposes at least security fixes. Keep the platform's security alerts for dependencies switched on
as well.

Updates pass the same checks as any other change. In a public repository, the service copies nothing
from private repositories into its pull requests, such as their release notes.

## Why

Small, regular updates are easier to review than rare, large jumps, and most security fixes arrive
without anyone having to watch for them; DEP-2 names those that do not. A pin the service does not
see, such as an action in a workflow, quietly grows old.

## Example

The service groups minor updates once a week and opens security updates at once. It also renews the
versions of the CI actions and the image tags in the `Dockerfile`, which nobody would look at
otherwise.
