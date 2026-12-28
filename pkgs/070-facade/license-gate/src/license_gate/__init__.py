from __future__ import annotations

import os
from collections import deque
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

from ._metadata import _license_from_dist, _standard_license

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python 3.10
    import tomli as tomllib  # type: ignore

PLUGIN_NAME = __name__.split(".")[0]

# Dependencies with valid open-source licenses whose metadata omits
# machine-readable license fields (no License header, no classifiers).
_KNOWN_SAFE_UNKNOWN_DEPS = {
    "markupsafe",  # BSD-3-Clause (bundled LICENSE.txt)
    "click",  # BSD-3-Clause (bundled LICENSE.txt)
}

_LICENSE_POLICY_DOC = (
    "https://github.com/groupsum/license-gate/blob/master/"
    "pkgs/070-facade/license-gate/README.md#error-handling"
)

def pytest_addoption(parser: pytest.Parser) -> None:
    """Register command-line options for license scanning."""
    group = parser.getgroup("pylicense")
    group.addoption(
        "--pylicense-mode",
        action="store",
        default="parameterized",
        choices=["parameterized", "aggregate"],
        help="Report licenses per dependency or as a single aggregate test.",
    )
    group.addoption(
        "--pylicense-package",
        action="store",
        default=None,
        help=(
            "Package name to inspect (defaults to project name in "
            "pyproject.toml)."
        ),
    )
    group.addoption(
        "--pylicense-allow-list",
        action="store",
        default=None,
        help="Comma-separated list of allowed license names.",
    )
    group.addoption(
        "--pylicense-disallow-list",
        action="store",
        default=None,
        help="Comma-separated list of forbidden license names.",
    )
    group.addoption(
        "--pylicense-accept-deps",
        action="store",
        default=None,
        help=(
            "Comma-separated list of dependency names to accept regardless of "
            "license."
        ),
    )


def _default_package(config: pytest.Config) -> str:
    pkg = config.getoption("--pylicense-package")
    if pkg:
        return pkg
    inifile = getattr(config, "inifile", None)
    if inifile and Path(inifile).suffix == ".toml":
        data = tomllib.loads(Path(inifile).read_text())
        project = data.get("project") or {}
        name = project.get("name")
        if name:
            return str(name)
    raise pytest.UsageError(
        "Could not determine package name; use --pylicense-package."
    )


@dataclass
class PackageLicense:
    license: str
    version: str


def _license_failure(
    dep: str,
    version: str,
    license: str,
    allow: set[str],
    disallow: set[str],
) -> str | None:
    target = f"{dep}=={version}"
    if license == "UNKNOWN":
        return (
            f"{target} has no recognized license metadata; inspect its installed "
            "distribution metadata and license files before deciding whether it "
            f"meets your policy. See {_LICENSE_POLICY_DOC}."
        )
    if disallow and license in disallow:
        return (
            f"{target} uses forbidden license {license}; it is listed in "
            "--pylicense-disallow-list. See "
            f"{_LICENSE_POLICY_DOC}."
        )
    if not _standard_license(license):
        return (
            f"{target} reports unrecognized license metadata {license!r}; verify "
            "the distribution metadata and license files before deciding whether "
            f"it meets your policy. See {_LICENSE_POLICY_DOC}."
        )
    if allow and license not in allow:
        return (
            f"{target} uses license {license}, which is not included in "
            "--pylicense-allow-list. See "
            f"{_LICENSE_POLICY_DOC}."
        )
    return None


@dataclass
class DependencyPath:
    path: tuple[str, ...]
    license: str
    version: str


_PKG_KEY = pytest.StashKey[str]()
_ALLOW_KEY = pytest.StashKey[set[str]]()
_DISALLOW_KEY = pytest.StashKey[set[str]]()
_ACCEPT_DEPS_KEY = pytest.StashKey[set[str]]()
_PATHS_KEY = pytest.StashKey[list[DependencyPath]]()
_LICENSES_KEY = pytest.StashKey[dict[str, PackageLicense]]()
_ITEMS_ADDED_KEY = pytest.StashKey[bool]()


def accept_dependencies(config: pytest.Config, names: set[str]) -> None:
    """Extend dependency exceptions for this pytest session."""
    config.stash.setdefault(_ACCEPT_DEPS_KEY, set()).update(canonicalize_name(n) for n in names)


def _collect_dependency_paths(pkg: str) -> list[DependencyPath]:
    paths: list[DependencyPath] = []
    queue: deque[tuple[str, tuple[str, ...]]] = deque([(pkg, (pkg,))])
    seen: set[str] = set()
    while queue:
        name, path = queue.popleft()
        canon = canonicalize_name(name)
        if canon in seen:
            continue
        seen.add(canon)
        try:
            dist = distribution(name)
        except PackageNotFoundError:
            if len(path) == 1:
                raise pytest.UsageError(
                    f"Distribution {name!r} is not installed; check "
                    "--pylicense-package."
                ) from None
            continue
        lic = _license_from_dist(dist)
        ver = dist.version
        if len(path) > 1:
            paths.append(DependencyPath(path, lic, ver))
        for req_str in dist.requires or []:
            req = Requirement(req_str)
            if req.marker and not req.marker.evaluate({"extra": ""}):
                continue
            try:
                distribution(req.name)
            except PackageNotFoundError:
                continue
            queue.append((req.name, path + (req.name,)))
    return paths


def _collect_licenses(pkg: str) -> dict[str, PackageLicense]:
    paths = _collect_dependency_paths(pkg)
    licenses: dict[str, PackageLicense] = {
        str(canonicalize_name(p.path[-1])): PackageLicense(p.license, p.version)
        for p in paths
    }
    try:
        dist = distribution(pkg)
        licenses[canonicalize_name(pkg)] = PackageLicense(
            _license_from_dist(dist), dist.version
        )
    except PackageNotFoundError:
        pass
    return licenses


class LicenseItem(pytest.Item):
    module = None  # Synthetic license cases have no Python test module.

    def __init__(
        self,
        name: str,
        parent: pytest.Collector,
        dep: str,
        version: str,
        license: str,
    ) -> None:
        super().__init__(name, parent)
        self.dep = dep
        self.version = version
        self.license = license

    def runtest(self) -> None:  # pragma: no cover - simple assertion
        allow: set[str] = self.config.stash.get(_ALLOW_KEY, set())
        disallow: set[str] = self.config.stash.get(_DISALLOW_KEY, set())
        accepted: set[str] = self.config.stash.get(_ACCEPT_DEPS_KEY, set())
        dep_canon = canonicalize_name(self.dep)
        if dep_canon in accepted:
            return
        if self.license == "UNKNOWN" and dep_canon in _KNOWN_SAFE_UNKNOWN_DEPS:
            return
        failure = _license_failure(
            self.dep, self.version, self.license, allow, disallow
        )
        if failure:
            pytest.fail(failure, pytrace=False)

    def reportinfo(self) -> tuple[Path, None, str]:
        return (
            Path.cwd(),
            None,
            f"license check for {self.dep}=={self.version} [{self.license}]",
        )


class LicenseAggregateItem(pytest.Item):
    module = None  # Synthetic license cases have no Python test module.

    def __init__(
        self,
        name: str,
        parent: pytest.Collector,
        licenses: dict[str, PackageLicense],
    ) -> None:
        super().__init__(name, parent)
        self.licenses = licenses

    def runtest(self) -> None:  # pragma: no cover - simple aggregation
        allow: set[str] = self.config.stash.get(_ALLOW_KEY, set())
        disallow: set[str] = self.config.stash.get(_DISALLOW_KEY, set())
        accepted: set[str] = self.config.stash.get(_ACCEPT_DEPS_KEY, set())
        failures = []
        for dep, info in sorted(self.licenses.items()):
            canon = canonicalize_name(dep)
            if canon in accepted:
                continue
            if info.license == "UNKNOWN" and canon in _KNOWN_SAFE_UNKNOWN_DEPS:
                continue
            failure = _license_failure(
                dep, info.version, info.license, allow, disallow
            )
            if failure:
                failures.append(failure)
        if failures:
            pytest.fail("\n".join(failures))

    def reportinfo(self) -> tuple[Path, None, str]:
        pkg = self.config.stash.get(_PKG_KEY, "package")
        return Path.cwd(), None, f"license aggregate check for {pkg}"


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "pylicense: dependency license checks")
    if config.getoption("help", default=False):
        return
    pkg = _default_package(config)
    config.stash[_PKG_KEY] = pkg
    paths = _collect_dependency_paths(pkg)
    config.stash[_PATHS_KEY] = paths
    config.stash[_LICENSES_KEY] = {
        str(canonicalize_name(p.path[-1])): PackageLicense(p.license, p.version)
        for p in paths
    }
    allow = _parse_list(
        config.getoption("--pylicense-allow-list"), "PYLICENSE_ALLOW_LIST"
    )
    disallow = _parse_list(
        config.getoption("--pylicense-disallow-list"),
        "PYLICENSE_DISALLOW_LIST",
    )
    accept_deps = {
        str(canonicalize_name(d))
        for d in _parse_list(
            config.getoption("--pylicense-accept-deps"),
            "PYLICENSE_ACCEPT_DEPS",
        )
    }
    config.stash[_ALLOW_KEY] = allow
    config.stash[_DISALLOW_KEY] = disallow
    accept_dependencies(config, accept_deps)


# Add the audit items before pytest applies its marker selection.
@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(
    session: pytest.Session, config: pytest.Config, items: list[pytest.Item]
) -> None:
    if config.stash.get(_ITEMS_ADDED_KEY, False):
        return
    config.stash[_ITEMS_ADDED_KEY] = True
    mode: str = config.getoption("--pylicense-mode")
    if mode == "parameterized":
        paths: list[DependencyPath] = config.stash[_PATHS_KEY]
        for dp in sorted(paths, key=lambda p: p.path):
            path_str = "::".join(dp.path)
            item = LicenseItem.from_parent(
                session,
                name=(
                    f"{PLUGIN_NAME}:license::{path_str}=={dp.version} "
                    f"[{dp.license}]"
                ),
                dep=dp.path[-1],
                version=dp.version,
                license=dp.license,
            )
            item.add_marker("pylicense")
            items.append(item)
    else:
        item = LicenseAggregateItem.from_parent(
            session,
            name=f"{PLUGIN_NAME}:license-aggregate::{config.stash[_PKG_KEY]}",
            licenses=config.stash[_LICENSES_KEY],
        )
        item.add_marker("pylicense")
        items.append(item)


def _parse_list(value: str | None, env: str) -> set[str]:
    val = value or os.getenv(env)
    if not val:
        return set()
    return {v.strip() for v in val.split(",") if v.strip()}


__all__ = [
    "DependencyPath",
    "PackageLicense",
    "_collect_dependency_paths",
    "_collect_licenses",
]
