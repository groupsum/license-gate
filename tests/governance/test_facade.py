import tomllib
from importlib.metadata import distribution
from pathlib import Path


def test_indexed_facade_registers_one_plugin() -> None:
    root = Path(__file__).resolve().parents[2]
    with (root / "index.toml").open("rb") as stream:
        members = tomllib.load(stream)["packages"]
    facade, = [member for member in members if member["id"] == "license-gate"]
    with (root / facade["path"] / "pyproject.toml").open("rb") as stream:
        project = tomllib.load(stream)["project"]
    installed = distribution(facade["name"])
    assert project["name"] == installed.metadata["Name"]
    assert [(ep.name, ep.value) for ep in installed.entry_points if ep.group == "pytest11"] == [
        ("license_gate", "license_gate")
    ]
