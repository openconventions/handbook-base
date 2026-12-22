+++
rule = "SEC-4"
+++

Ein Ordner außerhalb des Repositorys bleibt auch aus dem Nix-Store heraus. Liegt `{{private_dir}}`
darin, lässt ihn der Quellfilter der Flake aus.
