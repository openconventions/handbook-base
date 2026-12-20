+++
id = "REPO-1"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Repository names and the workspace"
short = "Repositories have short kebab-case names without the organisation's name and sit side by side in one workspace."
+++

## Rule

Name a repository in kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`) with a short noun and without the
organisation's name as a prefix. Names that a platform prescribes, such as `.github`, are the only
exception.

The local folder has the repository's name, and all repositories of the organisation sit side by
side in one workspace folder, which is not a repository itself. Besides the clones, the workspace
holds only the folder for private material (see SEC-4) and the folders of parallel work (see
AGT-8): no clones of third-party projects, no exports and no copies of other projects.

## Why

Kebab-case is common and works in every URL, and the organisation already is the namespace.
Folders side by side make references such as `../website/docs/` work for everyone (DOC-9), and
tools find every repository.

## Example

```text
example-co/          workspace, not a repository
├── _private/        material that never enters a repository (SEC-4)
├── app/
├── app.worktrees/   worktrees of app, one folder per branch (AGT-8)
├── handbook/
└── website/
```

`website`, `app` and `infra` rather than `example-co-website`, `Website` or `brand_assets`.
