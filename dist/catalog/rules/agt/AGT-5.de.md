+++
id = "AGT-5"
revision = 1
title = "Dateien für KI-Agenten haben feste Orte"
short = "Der Kern ist `.agents/handbook.md`, Kontext für KI-Agenten liegt in `.agents/`, Skills in `{{skills_dir}}`."
+++

## Rule

Leg die Dateien, die nur KI-Agenten brauchen, an feste Orte:

| Pfad | Inhalt |
| --- | --- |
| `.agents/handbook.md` | der Kern für KI-Agenten aus dem festgelegten Handbuch-Release (AGT-3) |
| `.agents/<thema>.md` | weiterer Kontext für KI-Agenten, der nicht nach `docs/` passt |
| `{{skills_dir}}<name>/SKILL.md` | Skills im Format Agent Skills, eigene oder aus dem Handbuch-Release |

Verlinke einen Skill aus dem Handbuch-Release, statt ihn zu kopieren. Sucht ein Werkzeug Skills in
einem anderen Ordner, bekommt es einen Link auf `{{skills_dir}}`, keinen zweiten Satz.

## Why

Wer ein Repository öffnet, findet Kern, Kontext und Skills immer an derselben Stelle, und alle
KI-Agenten sehen dieselben Skills. Ein Ablauf als Skill kostet erst Kontext, wenn er gebraucht
wird.

## Example

In der Referenzumsetzung findet Claude Code die Skills über einen Link `.claude/skills`, und ein
Skill aus dem Handbuch-Release wird aus `external/handbook/skills/` verlinkt:

```sh
mkdir -p .claude .agents/skills
ln -s ../.agents/skills .claude/skills
ln -s ../../external/handbook/skills/release-notes .agents/skills/release-notes
```
