from importlib.metadata import PathDistribution
from pathlib import Path

import pytest
from license_gate import _collect_dependency_paths
from packaging.markers import default_environment


def _distribution(tmp_path: Path, name: str, requirement: str = "") -> PathDistribution:
    dist_info = tmp_path / f"{name}-1.0.dist-info"
    dist_info.mkdir()
    metadata = (
        "Metadata-Version: 2.4\n"
        f"Name: {name}\n"
        "Version: 1.0\n"
        "License-Expression: MIT\n"
    )
    if requirement:
        metadata += f"Requires-Dist: {requirement}\n"
    (dist_info / "METADATA").write_text(metadata, encoding="utf-8")
    return PathDistribution(dist_info)


@pytest.mark.parametrize(
    ("marker", "included"),
    [
        ('python_version == "3.12"', True),
        ('python_version == "3.13"', False),
        ('sys_platform == "linux"', True),
        ('sys_platform == "win32"', False),
        ('extra == "docs"', False),
    ],
)
def test_dependency_paths_evaluate_environment_markers(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, marker: str, included: bool
) -> None:
    environment = default_environment()
    environment.update(python_version="3.12", sys_platform="linux")
    monkeypatch.setattr("packaging.markers.default_environment", environment.copy)

    distributions = {
        "example-root": _distribution(tmp_path, "example-root", f"example-dep; {marker}"),
        "example-dep": _distribution(tmp_path, "example-dep"),
    }
    monkeypatch.setattr("license_gate.distribution", distributions.__getitem__)

    paths = [dependency.path for dependency in _collect_dependency_paths("example-root")]
    assert paths == ([("example-root", "example-dep")] if included else [])
