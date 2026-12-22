+++
rule = "DEP-1"
+++

Where the handbook keeps the kit's Renovate configuration, Renovate is the service, for every
dependency of every repository, including the releases fetched with vendir (CODE-8); there is no
`.github/dependabot.yml`, and GitHub's dependency alerts stay on. `renovate.json` extends the preset
of the handbook release at exactly the version that `vendir.yml` vendors, and Renovate raises both
in one pull request. In a public repository, `renovate.json` sets `"fetchChangeLogs": "off"`, also in
one that does not follow the handbook, such as the organisation's profile. Every rule that a
repository adds to the preset has a `description` that says why.
