+++
rule = "REL-3"
+++

The way runs through `git tag -a v1.4.0`, `git push origin v1.4.0` and
`gh release create v1.4.0 --verify-tag --notes-file -`, fed with the version's section of the
changelog.
