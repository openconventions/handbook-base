+++
rule = "AGT-8"
+++

Jede Aufgabe ist ein Git-Worktree. Claude Code legt seine Worktrees in `.claude/worktrees/` an, das
in der `.gitignore` steht, und räumt sie auf. Ein von Hand angelegter Worktree heißt wie sein Branch
ohne dessen Typ: `sign-up` für den Branch `feat/sign-up` (GIT-2).
