+++
rule = "CI-3"
+++

Renovate's branches are `renovate/**`. The kit's workflow `.github/workflows/check.yml` has the form
this rule asks for, with the gate as `nix develop --command {{check_command}}`; what the repository
has to install goes into a step before it. The audit reports a workflow that would let Renovate
merge unchecked (`update-gate`).
