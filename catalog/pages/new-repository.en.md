+++
pack = "core"
+++

# Creating a repository

How a new repository of {{organisation}} starts. Creating it on the platform and changing its
settings there is up to whoever manages the platform.

## Steps

1. Choose its name and its description (REPO-1, REPO-2). It starts private unless a decision says
   otherwise (REPO-3).
2. Create the folder beside the other repositories and run `git init` in it.
3. Copy the `dist/` folder of the handbook release `v{{release_version}}` unchanged into
   `{{handbook_dir}}`.
4. In the new folder, let the handbook's tool write the first files and link the shared ones. The
   kind is `code`, `docs`, `assets`, `data` or `infra`, or several of them with commas:

   ```sh
   python3 {{handbook_dir}}tools/handbook.py init-repository . --kind docs --visibility private \
     --handbook-dir {{handbook_dir}} --licence "{{licence}}" --copyright "{{copyright}}"
   python3 {{handbook_dir}}tools/handbook.py apply .
   ```

   Give another licence or holder if the content needs one. Without Python, copy `repository.toml`
   and `AGENTS.md` from a neighbouring repository and adapt them.
5. Write the README: what the repository is and how to get started (DOC-6). Add to `AGENTS.md` what
   is special here, such as commands and hard limits.
6. With code, set up the tools and the one command that checks everything before the first feature.
7. Check the result: `python3 {{handbook_dir}}tools/handbook.py audit {{handbook_dir}} .`
8. Commit it, have the repository created on the platform with its description and access rights,
   and push.

## Afterwards

The repository takes over a new handbook release like any other update: replace the copy, run
`apply` and `audit`, and read the release's changelog.
