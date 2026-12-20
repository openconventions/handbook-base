+++
id = "REPO-1"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Repository names and the workspace"
short = "Repositories have short kebab-case names without the organisation's name; their clones share one layout."
+++

## Rule

Name a repository in kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`) with a short noun and without the
organisation's name as a prefix. Names that a platform prescribes, such as `.github`, are the only
exception.

The local folder has the repository's name, and the clones of the organisation follow one layout
that everyone who works on them shares, so that a neighbouring repository lies at the same relative
path for every person and tool (see DOC-9). Besides the clones, keep in the workspace, the place
that holds them, only what SEC-4 and AGT-8 place there: no clones of third-party projects, no
exports or copies of other projects.

## Why

Kebab-case is common and works in every URL, and the organisation already is the namespace. A
shared layout makes references such as `../website/docs/` work for everyone (DOC-9), and tools
find every repository. A folder among the clones that is not one of them is easily taken for one,
by people and by tools.

## Example

In the reference setup, all repositories of the organisation sit side by side in one workspace
folder that is not a repository itself; besides the clones, it holds only the folder for private
material and the folders of worktrees made by hand:

```text
example-co/          workspace, not a repository
├── _private/        material that never enters a repository (SEC-4)
├── app/
├── app.worktrees/   worktrees of app, one folder per branch (AGT-8)
├── handbook/
└── website/
```

`website`, `app` and `infra` rather than `example-co-website`, `Website` or `brand_assets`.
