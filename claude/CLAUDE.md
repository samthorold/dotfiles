# Global working preferences

This file (`~/.claude/CLAUDE.md`) is a symlink into `~/Projects/dotfiles/claude/` (github.com/samthorold/dotfiles), which holds Claude Code wiring and harness rules. The shared approach for all projects (vocabulary, Guides, Skills, Lessons) is the **Commons**, `~/Projects/commons` (github.com/samthorold/commons), symlinked to `~/.claude/commons`. **Both repos are public**: nothing in them may carry a secret or a private detail, **including the name of a private project**. Anything about the projects lives in the private portfolio repo, Imported below.

@~/.claude/commons/MAP.md

@~/.claude/commons/guides/global.md

@~/.claude/commons/guides/agentic-development.md

@~/.claude/commons/guides/project-knowledge.md

## Portfolio (private)

@~/Projects/portfolio/projects.md

## Every Bash call (Claude Code)

- **Run Bash commands as plain standalone invocations, one per call**: no brace groups, redirection, `&&` chains, `cd <dir> && …` or heredocs feeding an interpreter. Allow rules are prefix matches against the command string, so a compound command misses its rule and falls through to the auto-mode classifier, which denies external writes it can't tie to explicit authorization; and an agent in a worktree has a compound command refused whole. Write and change files with the Write/Edit tools, and run scripts by absolute path. *Remove when:* allow rules match a compound command by its parts, and the worktree check verifies chained commands.
- **The Bash tool runs zsh, not bash**, though the login shell is fish. An unquoted glob that matches no file fails the whole command ("no matches found"), so quote globs in arguments (`'--include=*.go'`). zsh never word-splits a variable (`env $v cmd` with `v="A=1 B=2"` passes one variable), so a command that builds several arguments from one string goes in a `sh` script, run by absolute path. *Remove when:* the Bash tool runs bash.

## Harness detail (Claude Code)

The rest of the harness rules live in files under `~/Projects/dotfiles/claude/harness/`; read one when its line applies.

- **Before editing the dotfiles or the Commons, or when a Guide or a `CLAUDE.md` grows**, read `instructions.md`: what goes where, pushing straight to `main`, and the cap on a session's instruction files.
- **When working in, briefing or cleaning up after an agent in a worktree, when setting up the commit→PR→merge flow in a repo, or when a command is refused after `gh pr merge`**, read `agents.md`.
- **When a project calls the Anthropic API, an environment variable a session needs is missing, or before starting a run that lasts hours**, read `environment.md`.
