+++
id = "GIT-3"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "One unit by squash, steps worth keeping by merge commit"
short = "A change that is one unit is squashed; one whose steps are worth keeping gets a merge commit; no rebase merges."
+++

## Rule

Before merging, ask one question: should the change stay traceable as one unit, or with its
individual steps?

| | One unit | Steps worth keeping |
| --- | --- | --- |
| Typical | fix, feature, documentation, update, release preparation | rework, larger delivery, a series of steps |
| Merge | squash: one commit on the main branch | merge commit (`--no-ff`): the steps stay |
| Message | the pull request title per GIT-1; the description says why and what follows | one commit per step per GIT-1; the merge message sums up the result |
| On the branch | work-in-progress, review and lint commits do not matter | moves, renames and formatting in commits of their own before the rework |

Do not rebase merge. The number of commits on a branch decides nothing: a fix with three review
corrections is one unit. There are no size thresholds and no duty to split work into several
pull requests; when work runs longer than about a week, integrate finished steps early, as far as
they are green and work on the main branch. Pull requests of the update service are one unit and
keep the texts it writes.

Keep what must last in Git, in commit messages, or in the documentation, never only on the
platform: pull request pages, review comments and the commits of deleted branches do not reliably
survive a move to another platform or a clean-up.

## Why

The main branch should tell the history in meaningful units, not in states of work. A unit as one
commit can be read, bisected and reverted as a whole. Where the steps carry value, a squash
destroys them: a rework in one commit moves and changes files at once, and `git log --follow` and
`git blame` find the history worse. A rebase merge rewrites every commit without marking where a
pull request begins and ends. One question instead of thresholds keeps the rule simple.

## Example

On GitHub, the reference setup allows squash and merge commits, switches rebase merging off,
takes the squash commit's message from the pull request title and description, and deletes
merged branches. Forgejo and GitLab offer the same methods under other names.
