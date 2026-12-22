+++
id = "GIT-2"
pack = "software"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "The main branch stays green; branches are short-lived"
short = "The main branch is always green; work happens on short-lived branches, by default named `<type>/<short-name>`."
+++

## Rule

Keep the main branch green: every state on it passes the repository's checks. Work on
short-lived branches and bring them back soon (GIT-3). A good default for their names is
`<type>/<short-name>`, with the types of GIT-1; branches of the update service keep the names it
gives them.

Small changes, such as a typo, may go directly to the main branch when the checks are green and
the repository does not forbid it. A repository may be stricter and refuse commits directly on
the main branch; one that steers live systems, such as a host configuration, takes every change
through a branch and the review its risk calls for (WORK-3).

## Why

Short branches mean small merges and few conflicts, especially when people and agents work in
parallel. Requiring a branch and a pull request for a typo would be ceremony.

## Example

`feat/event-groups` and `docs/handbook` are merged within days; `renovate/vitest-3.x` belongs to
the update service. In `infra`, a `pre-commit` hook and the platform's branch protection refuse
commits directly on `main`.
