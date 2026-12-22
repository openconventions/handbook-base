+++
pack = "core"
param = { emoji_style = "guided" }
+++

# Emoji legend

The emojis on the pages for people, each with one meaning (DOC-3). A page takes the one that fits
its topic and leaves out what no reader needs.

## Symbols

| Emoji | Meaning | Emoji | Meaning |
| --- | --- | --- | --- |
| `🏠` | start page | `🔐` | security, secrets |
| `📚` | documentation, overview | `🔑` | access, keys |
| `🚀` | getting started | `🧹` | tidy code |
| `💡` | tip, explanation | `🧪` | tests, checks |
| `⚠️` | caution, must | `🌿` | Git, branches |
| `📏` | rules, guidelines | `📌` | dependencies, versions |
| `✅` | done, allowed | `⚙️` | automation, releases |
| `❌` | failed, not allowed | `🖥️` | servers, operation |
| `🧭` | orientation, decisions, deviations | `💾` | backup, recovery |
| `🧩` | structure, parts | `🗄️` | databases |
| `🧰` | tools, commands | `🌐` | addresses, network |
| `🔧` | building, developing | `♿` | accessibility |
| `🔁` | ways of working, upkeep | `🎨` | design, brand |
| `🤖` | AI agents | `🌍` | publishing, the public |
| `✍️` | writing | `🤝` | open source, contributing |
| `🗣️` | language, tone | `🏛️` | roles, meetings |
| `📦` | repositories, packages | `🔬` | research data |
| `🗂️` | files, folders | `📋` | lists, minutes |
| `🏷️` | names, labels | `🔗` | further reading |
| `⏳` | limited in time | `🚧` | planned, in progress |
| `✨` | new | `🔄` | changed |
| `🐛` | fixed | `💥` | breaking change |
| `🐍` | Python | `🟦` | TypeScript |
| `🦀` | Rust | `🐚` | shell |

A repository may add symbols of its own and lists them in its `docs/README.md`.

## Forms that work well

These are suggestions; use one where it helps the reader.

- A line below the title of a sub-page leads back:
  `🏠 [Website](../README.md) · 📚 [Overview](README.md)`.
- A fact line below the introduction of a README names what matters most, such as
  `🌍 public · 🐍 Python · 🏛️ board of the club`.
- A callout is a quote block with a bold label: `> 💡 **Tip:** …` or `> ⚠️ **Caution:** …`.
- A long page starts with its gist: `> 💡 **In short:** …`.
