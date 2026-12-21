+++
id = "REL-1"
revision = 2
title = "Versionen folgen SemVer und wandern nie"
short = "Releases tragen SemVer und ein annotiertes Tag `vX.Y.Z`; Veröffentlichtes wird nie verschoben, überschrieben, gelöscht."
+++

## Rule

Gib allem, was du veröffentlichst, etwa einem Paket, einem Image, einem Handbuch oder einer Marke,
eine Version nach [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html), und schreib sie
überall gleich; nur das Präfix folgt dem Werkzeug:

| Wo | Format | Beispiel |
| --- | --- | --- |
| Git-Tag, annotiert | `vX.Y.Z` | `v1.4.0`, `v2.0.0-rc.1` |
| Release-Seite | `<Name> vX.Y.Z` | `Example Co App v1.4.0` |
| Paket-Manifest | `X.Y.Z` | `1.4.0` |
| Container-Image | `X.Y.Z`, wahlweise auch `sha-<commit>` | `registry.example.com/app:1.4.0` |

- Vorabversionen sind ganz normales SemVer, `X.Y.Z-beta.N` und danach `X.Y.Z-rc.N`, und sind als
  Vorabversion markiert.
- Ein veröffentlichtes Tag, eine Paketversion oder ein Image-Tag wird nie verschoben,
  überschrieben oder gelöscht; eine Korrektur bekommt eine neue Version.
- Ein Deployment nennt eine genaue Version, nie `latest`. Ein wanderndes Tag, etwa `X.Y` für
  Patch-Updates oder ein Kanal für eine Testinstanz, gibt es nur neben den genauen Tags, und es ist
  dokumentiert.
- Vor 1.0 darf eine Minor-Version brechen; das Changelog sagt es dann (siehe REL-2).
- Ein `CHANGELOG.md` mit einem Abschnitt `## [Unreleased]` gibt es genau dort, wo veröffentlicht wird.
- Ein Repository, dessen Releases andere Repositorys vendoren, legt ein in sich vollständiges
  `dist/` in den getaggten Commit, wie es der Release-Vertrag von Open Conventions
  (`spec/releases.md` in `openconventions/common`) beschreibt; dieser Ordner ist der einzige Vertrag
  mit seinen Verbrauchern.

Ein Repository, das nur ausgeliefert und von niemandem eingebunden wird, braucht keine Versionen,
bis jemand einen festen Stand davon festlegt.

## Why

Wer eine Version festlegt oder ausliefert, muss sich darauf verlassen können, dass sie morgen noch
dieselbe ist und dass `v1.2.3`, `1.2.3` und `:1.2.3` dasselbe meinen. An der Nummer allein sieht ein
Verbraucher bei SemVer, ob ein Update ihn brechen kann, und Vorabversionen sortieren richtig.

## Example

Das Repository `website` eines Vereins wird von seinem Hauptbranch ausgeliefert und hat keine
Versionen. Sein Repository `handbook` taggt `v1.3.0`, und die Repositorys des Vereins vendoren sein
`dist/` zu diesem Tag. Ein Fehler, der nach dem Tag auffällt, wird in `v1.3.1` behoben; `v1.3.0`
bleibt, wie es war.
