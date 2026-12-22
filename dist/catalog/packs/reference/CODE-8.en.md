+++
rule = "CODE-8"
+++

vendir fetches the `dist/` of a release tag into `external/<repo>/`, the handbook into
`{{handbook_dir}}`; never into `vendor/`, which would switch Go into its vendor mode. The repository
commits `vendir.yml`, `vendir.lock.yml` and the files, and `.gitattributes` sets `external/**
linguist-generated -text`.

- The gate verifies every release with `python3 {{handbook_dir}}tools/oc_release.py verify --vendir
  vendir.yml external/<repo>`; formatters and linters skip `external/` and `vendir.lock.yml`.
- Code reads the files directly, by path, through `imports` in `package.json` such as `#brand/*`, or
  a bundler's alias, never as a `file:` dependency, whose copy in `node_modules` goes stale.
- An update by hand changes the tag in `vendir.yml`, runs `vendir sync` and commits everything
  together; Renovate does the same (DEP-1).
- An entry with a Git source sets `lazy: true`: vendir then asks only the source whose entry changed,
  so an update does not fail on another one that the update service cannot read. After adding it, run
  `vendir sync` once with access to every source. An edited copy, which the gate finds, needs `vendir
  sync --lazy=false`. An entry with a local folder stays without it, or its changes are missed.
