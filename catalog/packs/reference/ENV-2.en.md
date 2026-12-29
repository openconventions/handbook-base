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
- No login account of a person has the numeric user ID of a user in a container. It could read that
  container's mounted data without `sudo` and, with the same group ID, its secrets in
  `/proc/<pid>/environ`.
- A socket or port that takes commands without a login, such as FastCGI or an admin API, is
  reachable only within its own project, never over a network that several projects share.

`docs/security.md` says in a few steps what to do in three cases:

- A host is compromised: cut it off, rebuild it from the repository, restore a backup from before
  the break-in and replace every secret it could read.
- An operator's key is compromised: first close its access to the hosts and the Git platform. Then
  remove it from the recipients and give the encrypted files a new data key and every secret in them
  a new value. Removing the recipient alone revokes nothing: the old key still opens the earlier
  commits, and the data key in them the later ones.
- An operator leaves: close their accounts on the hosts, at providers and on the Git platform the
  same day, and treat their key and the secrets they knew like compromised ones.

Hosts may differ in what they need, such as the tool for backups or the network; the layout and the
names stay.
