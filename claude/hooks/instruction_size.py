"""Measure the instruction files a Claude Code session loads, against its cap.

Claude Code caps a session's instruction files (the global CLAUDE.md, the
project's CLAUDE.md files, and everything they `@` Import) at 150k chars.
"""

import json
import re
import sys
from pathlib import Path
from typing import TextIO

CAP = 150_000
WARN_AT = 120_000
IMPORT = re.compile(r"(?<![\w`])@(\S+)")
CODE_SPAN = re.compile(r"`[^`]*`")
PROJECT_FILES = ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md")


def _imports(path: Path, home: Path) -> list[Path]:
    found = []
    in_fence = False
    for line in path.read_text().splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for target in IMPORT.findall(CODE_SPAN.sub("", line)):
            if target.startswith("~/"):
                found.append(home / target[2:])
            else:
                found.append(path.parent / target)
    return found


def _collect(path: Path, home: Path, seen: list[Path]) -> None:
    if not path.is_file() or path in seen:
        return
    seen.append(path)
    for target in _imports(path, home):
        _collect(target, home, seen)


def session_files(cwd: Path, home: Path) -> list[Path]:
    """The instruction files a session started in `cwd` loads, in load order."""
    seen: list[Path] = []
    _collect(home / ".claude" / "CLAUDE.md", home, seen)
    for directory in reversed([cwd, *cwd.parents]):
        for name in PROJECT_FILES:
            _collect(directory / name, home, seen)
    return seen


def _size(path: Path) -> int:
    return len(path.read_text())


def _warning(files: list[Path], total: int) -> str:
    largest = sorted(files, key=_size, reverse=True)[:5]
    lines = [
        f"Instruction files for this session total {total:,} chars, near Claude "
        f"Code's cap of {CAP:,}. Largest:",
        *(f"- {_size(path):,} {path}" for path in largest),
        "Trim before the cap is reached: see "
        "~/Projects/dotfiles/claude/harness/instructions.md.",
    ]
    return "\n".join(lines) + "\n"


def main(
    argv: list[str],
    stdin: TextIO = sys.stdin,
    stdout: TextIO = sys.stdout,
    home: Path = Path.home(),
) -> int:
    """`--hook`: a SessionStart hook, silent unless near the cap.

    Otherwise print each given directory's total (default: the current one).
    """
    if argv[:1] == ["--hook"]:
        cwd = Path(json.load(stdin)["cwd"])
        files = session_files(cwd, home)
        total = sum(map(_size, files))
        if total >= WARN_AT:
            stdout.write(_warning(files, total))
        return 0
    for arg in argv or ["."]:
        cwd = Path(arg).resolve()
        total = sum(map(_size, session_files(cwd, home)))
        stdout.write(f"{total} {cwd}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
