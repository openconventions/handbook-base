+++
rule = "CI-3"
+++

Die Branches von Renovate heißen `renovate/**`. Der Workflow `.github/workflows/check.yml` des Kits
hat die Form, die diese Regel verlangt, mit dem Prüftor als
`nix develop --command {{check_command}}`; was das Repository installieren muss, steht in einem
Schritt davor. Das Audit meldet einen Workflow, mit dem Renovate ungeprüft mergen könnte
(`update-gate`).
