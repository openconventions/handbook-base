+++
id = "DEP-2"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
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
| Lockfile maintenance, which renews indirect dependencies | less often, such as monthly; weekly where security fixes come only that way | by hand |

- A new release is proposed only once it has been public for `{{min_release_days}}` days, except for
  security fixes. Set the minimum age of a package manager to the same value.
- The fix of a flaw that is critical or already exploited, in something reachable from the internet,
  runs in production within three days, every other security fix with the next routine updates.
- The service knows of security flaws only in what its databases cover, usually the packages of
  programming languages. For everything else that is exposed, such as the image of an application or
  the operating system, someone subscribes to the security notices of its publisher.
- What needs work by hand, such as a new hash in the build, is merged by hand, and so is every
  update in a repository that steers live systems.
- By hand means checked like any change, a major version after a look at its release notes. Asking
  for a major version opens its pull request; it does not approve the merge.
- A runtime whose version stands in several places, such as the tool environment, images and package
  manifests, moves by hand, in one pull request that changes all of them.
- A branch of the service on which someone committed is taken over by hand and squashed, with a
  message that records the change (GIT-3).

## Why

Routine updates are many and rarely interesting; when the whole gate is green, a person has nothing
to add. A fixed rhythm keeps the batches small enough to trace a failure to one change. The minimum
age lowers the risk of taking over a compromised release, because such releases are often found in
their first days. A published critical flaw is often used within days, and a fix that no database
reports looks like any other update, or like none.

## Example

On Monday, one pull request raises eleven small updates of `website`; the gate is green, and the
service merges it. The new major version of the framework waits until someone asks for it, reads its
release notes and merges it.
