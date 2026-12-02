"""Tests that keep the skill folder installable as it is.

`skills/lucix/` is what install.sh copies into an agent's skill directory, away from the rest of the repository,
so it can't read pyproject.toml or the root license files. These tests fail when its copies drift from them.

    uv run pytest tests/test_skill.py
"""

import tomllib
from pathlib import Path

from packaging.requirements import Requirement

import lucix

ROOT = Path(__file__).parent.parent
SKILL = ROOT / "skills" / "lucix"
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]


def test_package_version_is_the_project_version():
    assert lucix.__version__ == PROJECT["version"]


def test_runner_requirements_are_the_project_dependencies():
    lines = (SKILL / "scripts" / "requirements.txt").read_text().splitlines()
    wanted = {str(Requirement(line)) for line in lines if line.strip() and not line.startswith("#")}
    assert wanted == {str(Requirement(dep)) for dep in PROJECT["dependencies"]}


def test_skill_name_is_its_folder_name():
    assert f"name: {SKILL.name}\n" in (SKILL / "SKILL.md").read_text().split("---")[1]


def test_skill_ships_the_root_licenses():
    for name in ["LICENSE", "CC-BY-SA-4.0"]:
        assert (SKILL / name).read_bytes() == (ROOT / name).read_bytes()
