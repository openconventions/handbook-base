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

Let an automated service propose updates, as pull or merge requests, for everything that is
pinned (see CODE-2): packages and lockfiles, and also CI actions, container images and vendored
releases. It proposes at least security fixes. Keep the platform's security alerts for
dependencies switched on as well.

Updates pass the same checks as any other change; DEP-2 says which of them merge by themselves. In a
public repository, the service copies no release notes of private repositories into its pull
requests, where everyone could read them.

## Why

Small, regular updates are easier to review than rare, large jumps, and security fixes arrive
without anyone having to watch for them. A pin the service does not see, such as an action in a
workflow, quietly grows old.

## Example

An update service, such as Renovate or Dependabot in the reference setup, groups minor updates
once a week and opens security updates at once. It also renews the versions of the actions in
`.github/workflows/`, the image tags in the `Dockerfile` and the release tag in `vendir.yml`, and
the platform's security alerts stay on next to it.
