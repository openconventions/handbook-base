+++
id = "AGT-4"
pack = "core"
level = "MUST"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "What agents may do"
short = "Git autonomy `{{git_autonomy}}`; deploying, live systems and publishing only on the operator's explicit instruction."

[params.git_autonomy]
description = "How far an agent may go in Git without asking."
default = "local"
enum = ["propose", "edit", "local", "branch", "merge"]
order = ["merge", "branch", "local", "edit", "propose"]
+++

## Rule

In Git, an agent works at the level `{{git_autonomy}}` without asking:

- `propose`: it changes no files; it suggests changes, such as a diff, and the operator
  applies them.
- `edit`: it changes files in the working tree but commits nothing; the operator reviews the
  changes and takes them over.
- `local`: it also commits locally; pushing needs an instruction.
- `branch`: it also pushes its own branches and opens pull or merge requests.
- `merge`: it also merges once the required checks are green.

The level says what an agent does without asking. The operator's explicit instruction for a task
allows a further Git step for that task, such as a commit at level `edit` or a push at level
`local`. A repository may set a stricter level in its `repository.toml`, never a looser one without
an exception. An update service is no agent in this sense: its configuration is its lasting, narrow
permission.

At every level, an agent deploys, changes live systems or reads their data only on the
operator's explicit instruction for that task. A merge or tag that deploys by itself counts as
deploying, so at level `merge` such merges also need that instruction. An agent publishes or
sends anything to other people, such as releases, posts, newsletters or messages to members or
customers, only on the operator's explicit instruction.

Creating a tag in the local repository is Git work. A version tag (`vX.Y.Z`) marks a release, so
pushing one is publishing and needs the operator's explicit instruction at every level, also
when its release reaches nobody by itself, such as a private image that nobody rolls out yet, as
does pushing any other tag that publishes or deploys something by itself.

## Why

Git work can be undone; a deployment, a change in a live system or a message to people often
cannot. The organisation sets how much Git work it hands to agents, while the rest stays with
people.

## Example

Asked to "ship the fix", an agent at level `local` fixes the code, runs the checks, commits and
says that pushing and deploying are still open; it does not start the deploy script by itself.
Asked to prepare the invitation to the general meeting, it writes the text and the list of
recipients, and the operator sends it or tells it to.
