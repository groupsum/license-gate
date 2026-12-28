from email.message import Message
from importlib.metadata import Distribution, PackageNotFoundError, PathDistribution
from pathlib import Path
from typing import cast

import pytest
from license_gate import (
    DependencyPath,
    _collect_licenses,
    _license_from_dist,
)

pytest_plugins = ["pytester"]


@pytest.mark.parametrize(
    "license",
    [
        "PSFL",
        "Apache-2.0 OR BSD-3-Clause",
        "Apache-2.0 AND CNRI-Python",
        "(MIT OR Apache-2.0) AND BSD-2-Clause",
        "MIT-0",
        "ISC",
        "BSD 3-Clause OR Apache-2.0",
    ],
)
def test_standard_license_expressions(license: str) -> None:
    from license_gate import _standard_license

    assert _standard_license(license)


@pytest.mark.parametrize(
    "license",
    [
        "UNKNOWN",
        "Custom",
        "MIT OR Custom",
        "MIT AND",
        "LicenseRef-Proprietary",
    ],
)
def test_invalid_or_unapproved_expression_is_rejected(license: str) -> None:
    from license_gate import _standard_license

    assert not _standard_license(license)


def test_help_lists_license_options_without_a_target(pytester: pytest.Pytester) -> None:
    result = pytester.runpytest("-p", "license_gate", "--help")

    assert result.ret == pytest.ExitCode.OK
    result.stdout.fnmatch_lines(["*--pylicense-mode*", "*--pylicense-package*"])


def test_audit_without_a_target_still_requires_a_package(pytester: pytest.Pytester) -> None:
    result = pytester.runpytest("-p", "license_gate")

    assert result.ret == pytest.ExitCode.USAGE_ERROR
    result.stderr.fnmatch_lines(["*Could not determine package name; use --pylicense-package.*"])


def test_parameterized_mode(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [DependencyPath(("dummy", "dep"), "MIT", "1.0")],
    )
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
    )
    result.assert_outcomes(passed=1)


def test_aggregate_mode(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [
            DependencyPath(("dummy", "dep"), "MIT", "1.0"),
            DependencyPath(("dummy", "dep2"), "Apache-2.0", "2.0"),
        ],
    )
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        "--pylicense-mode=aggregate",
    )
    result.assert_outcomes(passed=1)


def test_classifier_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    class DummyDist:
        def __init__(self) -> None:
            self.metadata = Message()
            self.metadata.add_header(
                "Classifier", "License :: OSI Approved :: MIT License"
            )
            self.requires = None
            self.version = "0"

    def fake_distribution(name: str) -> DummyDist:
        if name == "foo":
            return DummyDist()
        raise PackageNotFoundError

    monkeypatch.setattr(
        "license_gate.distribution", fake_distribution
    )
    licenses = _collect_licenses("foo")
    assert licenses["foo"].license == "MIT License"


def test_pep639_license_expression() -> None:
    class DummyDist:
        def __init__(self) -> None:
            self.metadata = Message()
            self.metadata["License-Expression"] = "BSD-2-Clause"

    assert _license_from_dist(cast(Distribution, DummyDist())) == "BSD-2-Clause"


def _distribution_with_files(root: Path, *filenames: str) -> Distribution:
    metadata_dir = root / "example-1.0.dist-info"
    metadata_dir.mkdir()
    (metadata_dir / "METADATA").write_text(
        "Metadata-Version: 2.4\nName: example\nVersion: 1.0\n",
        encoding="utf-8",
    )
    (metadata_dir / "RECORD").write_text(
        "".join(f"{filename},,\n" for filename in filenames), encoding="utf-8"
    )
    return PathDistribution(metadata_dir)


@pytest.mark.parametrize(
    ("filename", "license_name"),
    [("LICENSE", "MIT License"), ("COPYING", "Apache License")],
)
def test_bundled_license_file_fallback(
    tmp_path: Path, filename: str, license_name: str
) -> None:
    (tmp_path / filename).write_text(
        f"{license_name}\nExample notice\n", encoding="utf-8"
    )
    dist = _distribution_with_files(tmp_path, filename)

    assert _license_from_dist(dist) == license_name


@pytest.mark.parametrize(
    "contents",
    [
        pytest.param(None, id="unreadable-directory"),
        pytest.param(b"\xff", id="invalid-utf8"),
    ],
)
def test_bundled_license_fallback_skips_unreadable_entries(
    tmp_path: Path, contents: bytes | None
) -> None:
    unreadable = tmp_path / "LICENSE"
    if contents is None:
        unreadable.mkdir()
    else:
        unreadable.write_bytes(contents)
    (tmp_path / "COPYING").write_text("MIT License\nExample notice\n", encoding="utf-8")
    dist = _distribution_with_files(tmp_path, "LICENSE", "COPYING")

    assert _license_from_dist(dist) == "MIT License"


def test_bundled_license_fallback_reports_unknown_without_a_match(
    tmp_path: Path,
) -> None:
    (tmp_path / "LICENSE").write_text(
        "Unrecognized distribution notice\n", encoding="utf-8"
    )
    (tmp_path / "COPYING").write_bytes(b"\xff")
    dist = _distribution_with_files(tmp_path, "LICENSE", "COPYING")

    assert _license_from_dist(dist) == "UNKNOWN"


def test_legacy_apache_two_metadata_preserves_license_policy(
    pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch
) -> None:
    class DummyDist:
        metadata = Message()

    DummyDist.metadata["License"] = "Apache 2"
    license_name = _license_from_dist(cast(Distribution, DummyDist()))
    assert license_name == "Apache-2.0"
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [DependencyPath(("dummy", "dep"), license_name, "1.0")],
    )
    result = pytester.runpytest(
        "-p", "license_gate", "--pylicense-package=dummy"
    )
    result.assert_outcomes(passed=1)
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        "--pylicense-disallow-list=Apache-2.0",
    )
    result.assert_outcomes(failed=1)


def test_allow_disallow_lists(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [DependencyPath(("dummy", "dep"), "GPL", "1.0")],
    )
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        "--pylicense-allow-list=MIT",
    )
    result.assert_outcomes(failed=1)
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        "--pylicense-disallow-list=GPL",
    )
    result.assert_outcomes(failed=1)


@pytest.mark.parametrize("mode", ["parameterized", "aggregate"])
@pytest.mark.parametrize(
    ("license", "policy_option", "expected"),
    [
        (
            "UNKNOWN",
            None,
            (
                "has no recognized license metadata; inspect its installed distribution "
                "metadata and license files"
            ),
        ),
        (
            "MIT",
            "--pylicense-disallow-list=MIT",
            "uses forbidden license MIT; it is listed in --pylicense-disallow-list",
        ),
        (
            "GPL-3.0-only",
            "--pylicense-disallow-list=GPL-3.0-only",
            "uses forbidden license GPL-3.0-only; it is listed in --pylicense-disallow-list",
        ),
        (
            "Custom",
            None,
            (
                "reports unrecognized license metadata 'Custom'; verify the distribution "
                "metadata and license files"
            ),
        ),
        (
            "MIT",
            "--pylicense-allow-list=BSD-3-Clause",
            "uses license MIT, which is not included in --pylicense-allow-list",
        ),
    ],
)
def test_license_failures_explain_policy_and_next_steps(
    pytester: pytest.Pytester,
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
    license: str,
    policy_option: str | None,
    expected: str,
) -> None:
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [DependencyPath(("dummy", "dep"), license, "1.0")],
    )
    args = [
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        f"--pylicense-mode={mode}",
    ]
    if policy_option:
        args.append(policy_option)

    result = pytester.runpytest(*args)

    result.assert_outcomes(failed=1)
    output = " ".join(result.stdout.str().split())
    assert "dep==1.0" in output
    assert expected in output
    assert "README.md#error-handling" in output


def test_non_standard_license_and_accept_dependency(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [DependencyPath(("dummy", "dep"), "Custom", "1.0")],
    )
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
    )
    result.assert_outcomes(failed=1)
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        "--pylicense-accept-deps=dep",
    )
    result.assert_outcomes(passed=1)


def test_generic_policy_rejects_unlisted_dependency(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [DependencyPath(("dummy", "pycparser"), "Custom", "1.0")],
    )
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
    )
    result.assert_outcomes(failed=1)


def test_generic_policy_rejects_unlisted_dependency_aggregate(pytester: pytest.Pytester, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "license_gate._collect_dependency_paths",
        lambda pkg: [DependencyPath(("dummy", "numpy"), "Custom", "1.0")],
    )
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=dummy",
        "--pylicense-mode=aggregate",
    )
    result.assert_outcomes(failed=1)


@pytest.mark.parametrize("mode", ["parameterized", "aggregate"])
def test_missing_target_distribution_is_usage_error(
    pytester: pytest.Pytester, mode: str
) -> None:
    result = pytester.runpytest(
        "-p",
        "license_gate",
        "--pylicense-package=missing-zzz-123",
        f"--pylicense-mode={mode}",
    )
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    result.stderr.fnmatch_lines(["*missing-zzz-123*not installed*"])


def test_installed_target_without_dependencies_is_valid(
    pytester: pytest.Pytester,
) -> None:
    result = pytester.runpytest(
        "-p", "license_gate", "--pylicense-package=packaging"
    )
    assert result.ret != pytest.ExitCode.USAGE_ERROR
