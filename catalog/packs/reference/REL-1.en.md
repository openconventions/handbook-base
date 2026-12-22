+++
rule = "REL-1"
+++

The release page on GitHub is called `<product> vX.Y.Z`. Container images are
`ghcr.io/<organisation>/<name>` with the tags `X.Y.Z` and `sha-<commit>`, never `latest`, and carry
the OCI labels `org.opencontainers.image.version`, `.revision` and `.source`.
