"""Grant a repo the allow rules its agents need for the commit, PR and merge flow.

Sub-agents can't see authorization given to their parent in conversation:
only settings allow rules reach them. Merge authority is granted per repo,
never globally, so these go in the repo's own gitignored
`.claude/settings.local.json`. The worktree and branch rules let the parent
clean up after an agent that worked in a worktree.

Usage: agent_allowlist.py [repo]   (default: the current directory)
"""

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

ALLOW = [
    "Bash(git add*)",
    "Bash(git commit*)",
    "Bash(git fetch*)",
    "Bash(git merge*)",
    "Bash(git push*)",
    "Bash(git switch*)",
    "Bash(gh pr create*)",
    "Bash(gh pr merge*)",
    "Bash(git worktree remove*)",
    "Bash(git worktree prune*)",
    "Bash(git branch -d*)",
]


def _git_ignores(path: Path) -> bool:
    result = subprocess.run(
        ["git", "-C", str(path.parent), "check-ignore", "-q", str(path)],
        check=False,
    )
    return result.returncode == 0


def main(
    argv: list[str],
    stdout: TextIO = sys.stdout,
    is_ignored: Callable[[Path], bool] = _git_ignores,
) -> int:
    repo = Path(argv[0] if argv else ".").resolve()
    path = repo / ".claude" / "settings.local.json"
    data = json.loads(path.read_text()) if path.exists() else {}
    allow = data.setdefault("permissions", {}).setdefault("allow", [])
    added = [rule for rule in ALLOW if rule not in allow]
    allow.extend(added)
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")
    if added:
        stdout.write(f"Added to {path}:\n" + "".join(f"  {r}\n" for r in added))
    else:
        stdout.write(f"{path}: nothing to add\n")
    if not is_ignored(path):
        stdout.write(
            f"Warning: {path} is not ignored by git; add it to .gitignore, "
            "since merge authority is local to this machine.\n"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
