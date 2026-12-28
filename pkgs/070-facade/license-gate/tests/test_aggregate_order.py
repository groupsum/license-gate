import re

import pytest
from license_gate import DependencyPath

pytest_plugins = ["pytester"]


@pytest.mark.parametrize("reverse", [False, True])
def test_aggregate_failures_follow_normalized_name_order(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch, reverse: bool
) -> None:
    alpha = DependencyPath(("dummy", "Alpha_Dep"), "UNKNOWN", "2.0")
    zeta = DependencyPath(("dummy", "ZETA-dep"), "Custom", "1.0")
    expected = [
        "alpha-dep==2.0 has unknown license",
        "zeta-dep==1.0 uses non-standard license Custom",
    ]

    paths = [zeta, alpha] if reverse else [alpha, zeta]
    monkeypatch.setattr("license_gate._collect_dependency_paths", lambda _pkg: paths)
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        "--pylicense-mode=aggregate",
        "--tb=short",
    )
    result.assert_outcomes(failed=1)
    failures = re.findall(
        r"^E\s+(?:Failed: )?((?:alpha-dep|zeta-dep)==.+)$",
        result.stdout.str(),
        re.MULTILINE,
    )
    assert failures == expected
