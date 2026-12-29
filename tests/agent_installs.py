"""Run the pinned Skills CLI against each isolated project. No assistant credentials needed."""

import yaml
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from agent_targets import CLI, TARGETS

source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
build = ROOT / "build"
build.mkdir(exist_ok=True)
assert subprocess.check_output(["skills", "--version"], text=True).strip() == CLI
assert len({key for _, key, _ in TARGETS}) == len(TARGETS)
expected = {p.parent.name for p in (source / "skills").glob("*/SKILL.md")}
assert len(expected) == 17
for name, key, folder in TARGETS:
    with tempfile.TemporaryDirectory(dir=build) as tmp:
        project = Path(tmp)
        home = project / "user"
        home.mkdir()
        env = dict(os.environ, HOME=str(home), IRIS_MEMORY_DIR=str(home / "profile"),
                   DO_NOT_TRACK="1", DISABLE_TELEMETRY="1", PYTHONDONTWRITEBYTECODE="1")
        subprocess.run(["git", "init", "-q"], cwd=project, env=env, check=True)
        subprocess.run(["skills", "add", str(source), "-p", "--copy", "-a", key,
                        "--skill", "*", "-y"], cwd=project, env=env, check=True,
                       stdout=subprocess.DEVNULL)
        dest = project / folder
        assert {p.parent.name for p in dest.glob("*/SKILL.md")} == expected, key
        for path in (source / "skills").rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                installed = dest / path.relative_to(source / "skills")
                if key == "eve" and path.name == "SKILL.md":
                    # Eve normalizes YAML wrapping and leading blank lines.
                    def parts(file):
                        _, meta, body = file.read_text().split("---", 2)
                        return yaml.safe_load(meta), body.strip()
                    assert parts(installed) == parts(path), path
                else:
                    assert installed.read_bytes() == path.read_bytes(), (key, path)
        subprocess.run([sys.executable, dest / "iris/scripts/memory.py", "choices"],
                       cwd=project, env=env, check=True, stdout=subprocess.DEVNULL)
        print(key, folder, flush=True)
