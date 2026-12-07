## Machine setup (macOS)

- Add the terminal app under System Settings → Privacy & Security → Developer Tools,
  then restart it and any agent session running in it. Otherwise `syspolicyd`
  (Gatekeeper/XProtect) scans every newly linked executable on first launch, and
  `cargo test` (or `go test`) relinks its test binaries on every rebuild: each run after an edit can
  wait tens of seconds to minutes before tests that take seconds. The tell is a test
  binary reporting `finished in 0.07s` after a long wait, with `syspolicyd` high in
  `ps -Ao pcpu,comm -r`.
- Docker runs in Colima (no Docker Desktop login): `brew install colima docker docker-compose`,
  add `"cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"]` to
  `~/.docker/config.json`, then `colima start --memory 4 --cpu 4` (later starts keep the
  size; to resize, `colima stop` and start again with new flags). Colima's default VM
  (2 CPUs, 2 GiB) kills image builds that compile a large package, with no clearer error
  than the compiler exiting: one 120k-line generated Go SDK peaks at about 1.4 GB in a
  single compiler process.
- Keep `go` and `gopls` current: `go install golang.org/x/tools/gopls@latest` after each Go
  upgrade, then `killall gopls`. gopls supports only the two most recent Go releases, and
  an old one fails to type-check a module on a newer Go ("undefined" across an imported
  package), so `gopls rename` refuses with "package has errors" while `go build` is clean.

## Claude Code

- `claude/CLAUDE.md`: global instructions for every Claude Code session. It holds only
  wiring and the harness rules every Bash call needs, and Imports the rest.
- `claude/harness/`: the other harness rules, one file per job, each read when its
  when-line in `CLAUDE.md` applies.
- `claude/hooks/instruction_size.py`: a `SessionStart` hook that warns when a session's
  instruction files near Claude Code's 150k-char cap; with directories as arguments, it
  prints each one's total.
- `claude/bin/agent_allowlist.py <repo>`: grants a repo the allow rules its agents need
  to commit, open PRs and merge, in its `.claude/settings.local.json`.
- Tests: `uvx pytest -q claude/tests`.

The shared approach for all projects (vocabulary, Guides, Skills, Lessons) lives in
[commons](https://github.com/samthorold/commons). Wiring:

```sh
ln -s ~/Projects/dotfiles/claude/CLAUDE.md ~/.claude/CLAUDE.md
ln -s ~/Projects/commons ~/.claude/commons
# every commons Skill
for d in ~/.claude/commons/skills/*/; do ln -s "${d%/}" ~/.claude/skills/; done
```

Hooks are linked into `~/.claude/hooks/` and registered in `~/.claude/settings.json`
(not tracked). A hook that belongs to a Skill lives in that Skill's `hooks/` directory in
commons; a harness hook lives in `claude/hooks/` here:

```sh
mkdir -p ~/.claude/hooks
ln -s ~/.claude/commons/skills/handoff/hooks/handoff-list.py ~/.claude/hooks/
ln -s ~/Projects/dotfiles/claude/hooks/instruction_size.py ~/.claude/hooks/
```

```json
"hooks": {
  "SessionStart": [
    {"matcher": "startup|clear", "hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/instruction_size.py --hook", "timeout": 10}]},
    {"matcher": "clear", "hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/handoff-list.py", "timeout": 10}]}
  ]
}
```

`CLAUDE.md` also Imports a file from a private repo; on a machine without it, that
Import resolves to nothing.

Edit files in their repo (or through the symlinks) and commit.

## Vim

- http://www.viemu.com/vi-vim-cheat-sheet.gif
- http://www.fprintf.net/vimCheatSheet.html
