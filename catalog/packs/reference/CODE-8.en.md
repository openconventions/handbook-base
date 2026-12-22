+++
rule = "CODE-8"
+++

vendir fetches the `dist/` of a release tag into `external/<repo>/`, the handbook into
`{{handbook_dir}}`; never into `vendor/`, which would switch Go into its vendor mode. The repository
commits `vendir.yml`, `vendir.lock.yml` and the files, and `.gitattributes` sets
`external/** linguist-generated -text`.

```yaml
apiVersion: vendir.k14s.io/v1alpha1
kind: Config
directories:
  - path: external/brand
    contents:
      - path: .
        git:
          url: https://git.example.com/example-co/brand.git
          ref: v3.0.0
        lazy: true
        includePaths:
          - dist/**/*
        newRootPath: dist
```

- The gate verifies every release with
  `python3 {{handbook_dir}}tools/oc_release.py verify --vendir vendir.yml external/<repo>`, also one
  that `includePaths` limits to a part; formatters and linters skip `external/` and
  `vendir.lock.yml`.
- Code reads the files directly, by path, through `imports` in `package.json` such as `#brand/*`, or
  a bundler's alias, never as a `file:` dependency, whose copy in `node_modules` goes stale.
- An update by hand changes the tag in `vendir.yml`, runs `vendir sync` and commits everything
  together; Renovate does the same (DEP-1).
- `lazy: true` beside `git:` makes vendir ask only the source whose entry changed, so an update does
  not fail on another one that the update service cannot read. After adding it, run `vendir sync`
  once with access to every source. An edited copy, which the gate finds, needs
  `vendir sync --lazy=false`. An entry with a local folder stays without it, or its changes are
  missed.
- `vendir.lock.yml` records the subject of the release's commit. Where a public repository vendors a
  private release, that subject holds nothing private: `chore(release): <version>` says enough.
