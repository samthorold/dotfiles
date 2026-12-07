# Instruction files

Detail for `~/.claude/CLAUDE.md`. Read before editing the dotfiles or the Commons, or when a Guide or a `CLAUDE.md` grows.

- **Approach (Conventions, Stances, Procedures) goes in the Commons; wiring and Claude Code harness rules go in the dotfiles.** Read `~/.claude/commons/CONTEXT.md` before changing the Commons.
- **Edit files in their repo** (writing through a symlink also works, but never replace a symlink with a regular file), then commit and push straight to `main`, no PR, in both repos.
- **A harness rule that applies to every Bash call stays in `CLAUDE.md`; one that applies at a moment an agent recognises goes in a file under `claude/harness/`**, behind a when-line in `CLAUDE.md`. This is the Commons' *Condensed* (`CONTEXT.md`) applied to the harness: every loaded character costs context in every session.
- **Claude Code caps a session's instruction files at 150k chars in total** (the global `CLAUDE.md`, every `@` Import, and the project's `CLAUDE.md` files and their Imports) and warns at start when they exceed it. The `SessionStart` hook `claude/hooks/instruction_size.py` warns earlier, from 120k, naming the largest files, and is silent below that. To see totals while growing a Guide or a `CLAUDE.md`, run `python3 ~/Projects/dotfiles/claude/hooks/instruction_size.py <dir> [<dir> …]` (a directory's total is what a session started there loads). Keep a project's `CLAUDE.md` a map, as the Project knowledge Guide says: code facts in the code, reasons in the system design. *Remove when:* the limit is lifted or raised well above what Adopters load.
- **The scripts under `claude/` are tested**: `uvx pytest -q ~/Projects/dotfiles/claude/tests`. Change them test-first, as the Agentic development Guide says.
