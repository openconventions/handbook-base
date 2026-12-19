+++
id = "DEP-1"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Automated dependency updates"
short = "Dependencies are pinned and kept current by an automated update service."
+++

## Rule

Pin dependencies through lockfiles or exact versions, and let an automated service propose
updates as pull or merge requests, at least for security fixes. Updates pass the same checks and
review as any other change.

## Why

Small, regular updates are easier to review than rare, large jumps, and security fixes arrive
without anyone having to watch for them.

## Example

An update service, such as Renovate or Dependabot in the reference setup, groups minor updates
once a week and opens security updates at once.
