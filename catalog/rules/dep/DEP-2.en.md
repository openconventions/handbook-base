+++
id = "DEP-2"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Routine updates merge themselves, weighty ones by hand"
short = "Routine updates come `{{update_schedule}}` and merge themselves when green; majors and own releases are merged by hand."

[params.update_schedule]
description = "How often the update service proposes routine updates."
default = "weekly"
enum = ["daily", "weekly", "monthly"]

[params.min_release_days]
description = "How many days a new release must be public before it is proposed."
default = "3"
+++

## Rule

| Update | Proposed | Merged |
| --- | --- | --- |
| Minor, patch, digest and pin of outside dependencies | `{{update_schedule}}`, grouped in one pull request per repository | by the update service, once the whole gate is green (CI-3) |
| Major versions of outside dependencies | one pull request each, only when someone asks for it | by hand |
| Security fixes | at once, one pull request each | like their kind of update |
| Releases of the organisation's own shared parts (CODE-8) | at once | by hand |
| Lockfile maintenance, which renews indirect dependencies | less often than routine updates, such as monthly | by hand |

- A new release is proposed only once it has been public for `{{min_release_days}}` days, except
  for security fixes. Where a package manager has a minimum age of its own, set it to the same
  value.
- Automatic merges only where the service renews every derived file itself. An update that needs
  work by hand, such as a new hash in the build, is merged by hand, and so is every update in a
  repository that steers live systems.
- By hand means checked like any change: the gate, a look at the screen where needed, and for a
  major version its release notes first. Asking for a major version opens its pull request; it
  does not approve the merge.
- A runtime whose version stands in several places, such as the tool environment, images and
  package manifests, moves by hand, in one pull request that changes and checks all of them.
- Once someone commits on a branch of the service, it is taken over by hand and squashed with a
  message that records the change (GIT-3).

## Why

Routine updates are many and rarely interesting; when the whole gate is green, a person has
nothing to add. What needs work or judgement stays a deliberate decision. A fixed rhythm keeps the
batches small enough to trace a failure to one change. The minimum age lowers the risk of taking
over a compromised release, because such releases are often found in their first days; it is no
guarantee, and it does not always cover the indirect dependencies of a lockfile maintenance.

## Example

In the reference setup, the Renovate preset of the handbook release extends
`schedule:{{update_schedule}}` (weekly: Monday before 4 am in the preset's time zone) and sets
`"minimumReleaseAge": "{{min_release_days}} days"`, groups minor and patch updates, and automerges
them. `infra` switches automerge off for everything:

```json
{ "packageRules": [{ "matchPackageNames": ["*"], "automerge": false }] }
```
