+++
rule = "AGT-8"
+++

Each task is a Git worktree. Claude Code creates its worktrees in `.claude/worktrees/`, which
`.gitignore` lists, and cleans them up. A worktree made by hand is named like its branch without the
type: `sign-up` for the branch `feat/sign-up` (GIT-2).
