+++
rule = "REL-3"
+++

Der Weg führt über `git tag -a v1.4.0`, `git push origin v1.4.0` und
`gh release create v1.4.0 --verify-tag --notes-file -`, gespeist aus dem Abschnitt der Version im
Changelog.
