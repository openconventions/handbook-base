+++
rule = "REL-1"
+++

Die Release-Seite auf GitHub heißt `<Produkt> vX.Y.Z`. Container-Images heißen
`ghcr.io/<organisation>/<name>` mit den Tags `X.Y.Z` und `sha-<commit>`, nie `latest`, und tragen
die OCI-Labels `org.opencontainers.image.version`, `.revision` und `.source`.
