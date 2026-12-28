"""C28 — install.sh runs with the options that the real ``claude`` accepts.

It called ``claude mcp add … --url`` and ``--scope global`` (both refused), then read folders
that are no longer in the repository.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ORBIADS = Path(__file__).resolve().parents[2]
URL = "https://orbiads.com/mcp"
# Same refusals as the real command: unknown option, unknown scope, missing URL.
FAKE_CLAUDE = """#!/usr/bin/env bash
echo "$*" >> "$HOME/calls.log"
shift 2
args=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --transport) shift ;;
    --scope) shift; [[ "$1" =~ ^(local|user|project)$ ]] || { echo "Invalid scope: $1" >&2; exit 1; } ;;
    -*) echo "error: unknown option '$1'" >&2; exit 1 ;;
    *) args+=("$1") ;;
  esac
  shift
done
"""

pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")


@pytest.fixture
def run(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in {
        "claude": FAKE_CLAUDE,
        "pipx": '#!/usr/bin/env bash\necho "pipx $*" >> "$HOME/calls.log"\n',
        "orbiads": "#!/usr/bin/env bash\necho 'orbiads test'\n",
    }.items():
        (bin_dir / name).write_text(body, encoding="utf-8")
        (bin_dir / name).chmod(0o755)

    def _run(*args):
        done = subprocess.run(
            ["bash", str(ORBIADS / "install.sh"), *args],
            env={"HOME": str(tmp_path), "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"},
            capture_output=True, text=True, encoding="utf-8", timeout=60,
        )
        assert done.returncode == 0, done.stdout + done.stderr
        log = tmp_path / "calls.log"
        return done.stdout, log.read_text(encoding="utf-8").splitlines() if log.exists() else []

    return _run


@pytest.mark.parametrize(("options", "scope"), [((), "local"), (("--global",), "user")])
def test_claude_registers_the_server(run, tmp_path, options, scope):
    _, calls = run("claude", *options)
    assert f"mcp add --transport http --scope {scope} orbiads {URL}" in calls
    assert f"mcp remove --scope {scope} orbiads" in calls


def test_skills_are_copied_with_their_references(run, tmp_path):
    run("skills", "--copy")
    run("skills", "--copy")  # a second run updates, it does not nest folders
    for skill in (ORBIADS / "skills").iterdir():
        expected = sorted(p.relative_to(skill) for p in skill.rglob("*") if p.is_file())
        target = tmp_path / ".claude" / "skills" / f"orbiads-{skill.name}"
        assert sorted(p.relative_to(target) for p in target.rglob("*") if p.is_file()) == expected
        assert any("references" in p.parts for p in expected)


def test_all_prints_the_codex_and_gemini_configuration(run):
    out, _ = run("all")
    assert f'url = "{URL}"' in out
    assert f'"httpUrl": "{URL}"' in out
