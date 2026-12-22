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
organisation's name as a prefix. Names that a platform prescribes are the only exception.

The local folder has the repository's name, and the clones of the organisation follow one layout
that everyone who works on them shares, so that a neighbouring repository lies at the same relative
path for every person and tool (DOC-9). Beside the clones, keep only the folder for private material
(SEC-4) and the working copies of parallel tasks: no clones of third-party projects, no exports or
copies of other projects.

## Why

The organisation already is the namespace. A shared layout makes references such as
`../website/docs/` work for everyone, and a folder among the clones that is not one of them is
easily taken for one, by people and by tools.

## Example

```text
example-co/          the workspace, not a repository
├── _private/        material that never enters a repository
├── app/
├── handbook/
└── website/
```

`website` and `app` rather than `example-co-website` or `Website_neu`.
