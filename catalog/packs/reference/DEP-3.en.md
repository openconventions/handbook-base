+++
rule = "DEP-3"
+++

Renovate runs self-hosted, hourly, as a GitHub App of the organisation that is installed only on its
repositories; each run gets a token that lasts one hour. Image, version and configuration live in
the repository of the host that runs it, the App's private key only in the secret store of that
host. An agent in any other repository changes nothing about this operation; requests go to whoever
runs the host. A hosted service meets the rule as well.
