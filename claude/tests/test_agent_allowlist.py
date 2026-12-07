import io
import json
from pathlib import Path

import agent_allowlist


def settings(repo: Path) -> dict:
    return json.loads((repo / ".claude" / "settings.local.json").read_text())


def run(repo: Path, ignored: bool = True) -> str:
    out = io.StringIO()
    code = agent_allowlist.main(
        [str(repo)], stdout=out, is_ignored=lambda path: ignored
    )
    assert code == 0
    return out.getvalue()


def test_creates_settings_with_every_entry(tmp_path):
    run(tmp_path)

    assert settings(tmp_path)["permissions"]["allow"] == agent_allowlist.ALLOW


def test_keeps_existing_settings_and_adds_only_whats_missing(tmp_path):
    path = tmp_path / ".claude" / "settings.local.json"
    path.parent.mkdir()
    path.write_text(
        json.dumps(
            {
                "permissions": {"allow": ["Bash(ls*)", "Bash(git push*)"], "deny": ["x"]},
                "env": {"A": "1"},
            }
        )
    )

    run(tmp_path)
    second = run(tmp_path)

    result = settings(tmp_path)
    allow = result["permissions"]["allow"]
    assert allow[:2] == ["Bash(ls*)", "Bash(git push*)"]
    assert sorted(allow) == sorted({"Bash(ls*)", *agent_allowlist.ALLOW})
    assert result["permissions"]["deny"] == ["x"]
    assert result["env"] == {"A": "1"}
    assert "nothing to add" in second


def test_warns_when_settings_file_is_not_ignored_by_git(tmp_path):
    message = run(tmp_path, ignored=False)

    assert "not ignored by git" in message
