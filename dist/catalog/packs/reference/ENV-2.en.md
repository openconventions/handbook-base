+++
rule = "ENV-2"
+++

A repository `infra` that describes NixOS hosts with their Compose projects has this layout, so whoever
knows one finds their way in the next:

| Place | Holds |
| --- | --- |
| `hosts/<host>/` | one module per concern, such as `hardware.nix`, `disko.nix`, `networking.nix`, `sops.nix`; `default.nix` imports them |
| `modules/` | NixOS modules that several hosts or stacks use |
| `stacks/<project>/` | one Compose project: `compose.yml`, its templates, its NixOS part and the notes on update and recovery |
| `deploy` | the one way onto a host; it takes the host from the flake and deploys only what is committed |
| `{{check_command}}`, `tests/` | the gate, and the tests in virtual machines that run on demand |
| `docs/` | architecture, operating model, deployment, security, recovery and naming |

- A container is called `<project>_<function>`. The function is the key of its Compose service and says
  what the container does, not which software runs in it: `server`, `web`, `worker`, `db`, `cache`,
  `proxy`. A change of software then changes the image and no name.
- Persistent data lies in `/docker/<project>/<software>/`, named after the software whose format it
  has, so old and new data lie side by side during a change.
- `docs/naming.md` lists the words in use, and the gate compares the Compose files with it.

Hosts may differ in what they need, such as the tool for backups or the network; the layout and the
names stay.
