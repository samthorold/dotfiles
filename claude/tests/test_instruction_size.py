import io
import json
from pathlib import Path

import instruction_size


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def test_counts_global_file_and_its_home_imports(tmp_path):
    home = tmp_path / "home"
    project = tmp_path / "work" / "proj"
    project.mkdir(parents=True)
    write(home / ".claude" / "CLAUDE.md", "global\n@~/guides/a.md\n")
    write(home / "guides" / "a.md", "aaaa")

    files = instruction_size.session_files(project, home)

    assert files == [
        home / ".claude" / "CLAUDE.md",
        home / "guides" / "a.md",
    ]


def test_counts_project_files_from_parents_down_with_relative_imports(tmp_path):
    home = tmp_path / "home"
    project = tmp_path / "work" / "proj"
    write(tmp_path / "work" / "CLAUDE.md", "parent")
    write(project / "CLAUDE.md", "project\n@docs/scope.md\n")
    write(project / "docs" / "scope.md", "scope")
    write(project / "CLAUDE.local.md", "local")
    write(project / ".claude" / "CLAUDE.md", "dot-claude")

    files = instruction_size.session_files(project, home)

    assert files == [
        tmp_path / "work" / "CLAUDE.md",
        project / "CLAUDE.md",
        project / "docs" / "scope.md",
        project / "CLAUDE.local.md",
        project / ".claude" / "CLAUDE.md",
    ]


def test_ignores_code_and_addresses_and_survives_cycles(tmp_path):
    home = tmp_path / "home"
    project = tmp_path / "proj"
    write(project / "a.md", "never")
    write(
        project / "CLAUDE.md",
        "mail me@a.md, or see `@a.md` and (`@a.md`)\n"
        "```\n@a.md\n```\n"
        "@b.md\n",
    )
    write(project / "b.md", "@CLAUDE.md\n")

    files = instruction_size.session_files(project, home)

    assert files == [project / "CLAUDE.md", project / "b.md"]


def run_hook(project: Path, home: Path) -> str:
    out = io.StringIO()
    stdin = io.StringIO(json.dumps({"cwd": str(project)}))
    code = instruction_size.main(["--hook"], stdin=stdin, stdout=out, home=home)
    assert code == 0
    return out.getvalue()


def test_hook_is_silent_below_the_warning_line(tmp_path):
    project = tmp_path / "proj"
    write(project / "CLAUDE.md", "x" * (instruction_size.WARN_AT - 1))

    assert run_hook(project, tmp_path / "home") == ""


def test_hook_warns_with_the_largest_files_above_the_warning_line(tmp_path):
    project = tmp_path / "proj"
    write(project / "CLAUDE.md", "x" * instruction_size.WARN_AT + "\n@big.md\n")
    write(project / "big.md", "y" * 10_000)

    message = run_hook(project, tmp_path / "home")

    assert "150,000" in message
    assert str(project / "CLAUDE.md") in message
    assert message.index("CLAUDE.md") < message.index("big.md")


def test_cli_reports_each_directorys_total(tmp_path):
    home = tmp_path / "home"
    write(home / ".claude" / "CLAUDE.md", "g" * 10)
    one = write(tmp_path / "one" / "CLAUDE.md", "1" * 5).parent
    two = (tmp_path / "two").resolve()
    two.mkdir()
    out = io.StringIO()

    code = instruction_size.main(
        [str(one), str(two)], stdin=io.StringIO(), stdout=out, home=home
    )

    assert code == 0
    assert out.getvalue().splitlines() == [f"15 {one}", f"10 {two}"]
