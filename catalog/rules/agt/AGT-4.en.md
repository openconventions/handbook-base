+++
id = "AGT-4"
pack = "core"
level = "MUST"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
core = true
title = "What agents may do"
short = "Git autonomy `{{git_autonomy}}`; deploying, production and publishing only on the operator's explicit order."

[params.git_autonomy]
description = "How far an agent may go in Git without asking."
default = "local"
enum = ["propose", "local", "branch", "merge"]
+++

## Rule

In Git, an agent works at the level `{{git_autonomy}}` without asking:

- `propose`: it suggests changes; the operator applies them.
- `local`: it changes files and commits locally; pushing needs a request.
- `branch`: it also pushes its own branches and opens pull or merge requests.
- `merge`: it also merges once the required checks are green.

At every level, an agent deploys, changes production systems or reads production data only on
the operator's explicit order for that task. A merge or tag that deploys by itself counts as
deploying, so at level `merge` such merges also need that order. An agent publishes anything to
users, such as releases, messages or posts, only on the operator's explicit request.

## Why

Git work can be undone; a deployment, a change in production or a message to users often cannot.
The organisation sets how much Git work it hands to agents, while the rest stays with people.

## Example

Asked to "ship the fix", an agent at level `local` fixes the code, runs the checks, commits and
asks before pushing. It runs the deploy script only when the operator asks for the deployment.
