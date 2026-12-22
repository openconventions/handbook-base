+++
rule = "AGT-8"
+++

An agent's worktrees live inside the repository under `.claude/worktrees/`, which `.gitignore` lists
and the agent's tool cleans up. A worktree made by hand is named like its branch without the type
(GIT-2).
