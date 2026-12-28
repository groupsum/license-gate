# license-gate

<!-- readme-standards:begin branding -->
<p align="center"><a href="https://github.com/groupsum/license-gate"><img src="https://github.com/groupsum/license-gate/blob/master/docs/assets/license-gate.png?raw=true" alt="License Gate logo" width="300"></a></p>
<p align="center"><strong>license-gate</strong></p>
<p align="center">Check installed Python dependency licenses through pytest</p>
<p align="center">
<a href="https://pypi.org/project/license-gate/"><img alt="pypi: license-gate" src="https://img.shields.io/pypi/v/license-gate?labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/pyproject.toml"><img alt="Source version: 0.1.4" src="https://img.shields.io/static/v1?label=Source%20version&amp;message=0.1.4&amp;labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/pyproject.toml"><img alt="Python: &gt;=3.10,&lt;3.15" src="https://img.shields.io/static/v1?label=Python&amp;message=%3E%3D3.10%2C%3C3.15&amp;labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/pyproject.toml"><img alt="Layer: facade" src="https://img.shields.io/static/v1?label=Layer&amp;message=facade&amp;labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/README.md#lifecycle-and-migration"><img alt="Lifecycle: experimental" src="https://img.shields.io/static/v1?label=Lifecycle&amp;message=experimental&amp;labelColor=292421&amp;color=67437E"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/static/v1?label=License&amp;message=Apache-2.0&amp;labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/NOTICE"><img alt="Notice: attribution" src="https://img.shields.io/static/v1?label=Notice&amp;message=attribution&amp;labelColor=292421&amp;color=994525"></a>
</p>
<p align="center">
<a href="https://pypi.org/project/license-gate/"><img alt="Monthly PyPI downloads: license-gate" src="https://img.shields.io/pypi/dm/license-gate?labelColor=292421&amp;color=08704E"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/README.md"><img alt="README hits: license-gate" src="https://hits.sh/github.com/groupsum/license-gate/pkgs/070-facade/license-gate/README.md.svg?label=README%20hits&amp;labelColor=292421&amp;color=08704E"></a>
</p>
<p align="center">
<a href="https://github.com/groupsum/license-gate/actions/workflows/ci.yml"><img alt="README standards: CI gate" src="https://img.shields.io/static/v1?label=README%20standards&amp;message=CI%20gate&amp;labelColor=292421&amp;color=67437E"></a>
<a href="https://github.com/groupsum/license-gate/actions/workflows/ci.yml"><img alt="Tests: repository CI" src="https://img.shields.io/static/v1?label=Tests&amp;message=repository%20CI&amp;labelColor=292421&amp;color=67437E"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/README.md#certification-status"><img alt="Certification: not certified" src="https://img.shields.io/static/v1?label=Certification&amp;message=not%20certified&amp;labelColor=292421&amp;color=805500"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/.ssot/registry.json"><img alt="Governance: repository policy" src="https://img.shields.io/static/v1?label=Governance&amp;message=repository%20policy&amp;labelColor=292421&amp;color=67437E"></a>
<a href="https://github.com/groupsum/license-gate/actions/workflows/ci.yml"><img alt="Evidence: test suite" src="https://img.shields.io/static/v1?label=Evidence&amp;message=test%20suite&amp;labelColor=292421&amp;color=67437E"></a>
</p>
<p align="center"><a href="#overview">Overview</a> · <a href="#installation">Installation</a> · <a href="#quick-start">Quick Start</a> · <a href="#usage">Usage</a> · <a href="#public-api-and-import-surfaces">API</a> · <a href="#contributing">Contributing</a> · <a href="#governance">Governance</a> · <a href="#license">License</a></p>
<!-- readme-standards:end branding -->

---

## Overview

### Summary

License Gate audits the installed dependency graph of a Python distribution using pytest.

### Why This Package

A wheel can resolve different dependencies from an editable workspace. Running in the consumer environment checks the versions actually installed.

### When to Use

Run after installing the candidate distribution and its runtime dependencies in a clean environment.

### Features

Choose one case per dependency or a single aggregate result. Reports include dependency identities, versions and license metadata.

### Non-Goals

The scanner reads distribution metadata and bundled license files. Legal review and source-code license attribution remain separate tasks.

---

## Getting Started

### Prerequisites

Use a supported Python interpreter and install the distribution under review in the same environment as pytest.

### Installation

Install [License Gate from PyPI](https://pypi.org/project/license-gate/). In a uv project, add it to your test dependency group:

```bash
uv add --group test "pytest>=8" license-gate
```

For a direct install, use the commands below.

#### Install with uv

<!-- readme-standards:begin installation.uv -->
```bash
uv add license-gate
```
<!-- readme-standards:end installation.uv -->

#### Install with pip

<!-- readme-standards:begin installation.pip -->
```bash
python -m pip install license-gate
```
<!-- readme-standards:end installation.pip -->

#### Install with Poetry

<!-- readme-standards:begin installation.poetry -->
```bash
poetry add license-gate
```
<!-- readme-standards:end installation.poetry -->

### Quick Start

#### Example

<!-- readme-standards:begin example.quick-start -->
Source: [examples/quick_start.sh](https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/examples/quick_start.sh).

```bash
pytest --pylicense-package=license-gate
```
<!-- readme-standards:end example.quick-start -->

#### Expected Result

The parameterized command produces pytest cases for installed dependencies. An unaccepted dependency with an unknown license fails the run.

---

## Usage

### Common Workflows

Merge this example into your project's `pyproject.toml`. Keep your existing test dependencies and pytest options, and use your installed distribution's name as the audit target. This example audits License Gate itself.

<!-- readme-standards:begin example.usage -->
Source: [examples/usage.toml](https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/examples/usage.toml).

```toml
[dependency-groups]
test = ["pytest>=8", "license-gate"]

[tool.pytest.ini_options]
addopts = [
    "--pylicense-package=license-gate",
    "--pylicense-mode=aggregate",
    "--pylicense-allow-list=MIT,BSD-2-Clause,BSD License",
    "--pylicense-disallow-list=GPL-3.0-only",
    "--pylicense-accept-deps=packaging",
]
```
<!-- readme-standards:end example.usage -->

### Configuration

Run pytest from your project root so it reads the configuration:

```bash
uv run --group test pytest
```

Aggregate mode adds one license audit result to the run. Use `--pylicense-mode=parameterized` for one case per dependency path. See the [configuration guide](https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/src/license_gate/AGENTS.md) for isolated wheel checks.

Each policy flag takes a comma-separated list. Use license values as reported by License Gate, and use distribution names for dependency exceptions.

- `--pylicense-allow-list` requires each audited dependency's license to match a listed value.
- `--pylicense-disallow-list` rejects listed licenses even if they also appear in the allow list.
- `--pylicense-accept-deps` exempts the named distributions from both checks. The example exempts `packaging` to show how an exception works. Use exceptions your project has reviewed.

#### Environment variables

Each policy option can also be set with an environment variable:

| Environment variable | Command-line option | Value |
| --- | --- | --- |
| `PYLICENSE_ALLOW_LIST` | `--pylicense-allow-list` | Allowed license names |
| `PYLICENSE_DISALLOW_LIST` | `--pylicense-disallow-list` | Forbidden license names |
| `PYLICENSE_ACCEPT_DEPS` | `--pylicense-accept-deps` | Distribution names to accept regardless of license |

A nonempty command-line option, including one set in `addopts`, takes precedence over its environment variable. The two values are not merged. If the option is missing or empty, the environment value is used. If both are missing or empty, that policy list is empty.

Values are comma-separated. Whitespace around each entry is ignored, and empty entries are ignored, so `MIT, BSD-2-Clause` and `MIT,BSD-2-Clause` mean the same list.

In a POSIX shell:

```bash
export PYLICENSE_ALLOW_LIST="MIT, BSD-2-Clause"
export PYLICENSE_DISALLOW_LIST="GPL-3.0-only"
export PYLICENSE_ACCEPT_DEPS="packaging"
pytest --pylicense-package=license-gate
```

In PowerShell:

```powershell
$env:PYLICENSE_ALLOW_LIST = "MIT, BSD-2-Clause"
$env:PYLICENSE_DISALLOW_LIST = "GPL-3.0-only"
$env:PYLICENSE_ACCEPT_DEPS = "packaging"
pytest --pylicense-package=license-gate
```

### Error Handling

The failure message distinguishes a license forbidden by `--pylicense-disallow-list` from a license missing from `--pylicense-allow-list`. It also links here when metadata is unknown or unrecognized. Those cases require review; the plugin does not infer a license or change the policy for you.

To inspect metadata for an installed distribution, replace `some-package` with the dependency name from the failed case and run this in the same environment as pytest:

```bash
python -c "from importlib.metadata import distribution; d=distribution('some-package'); print('License-Expression:', d.metadata.get('License-Expression')); print('License:', d.metadata.get('License')); print('Classifiers:', d.metadata.get_all('Classifier')); print('License files:', [str(p) for p in (d.files or []) if 'license' in str(p).lower()])"
```

Metadata can be incomplete or use a non-standard expression. Review the reported fields and the distribution's license files before changing `--pylicense-allow-list` or `--pylicense-disallow-list`. Do not add a dependency exception until your project has reviewed and recorded the reason.

### Best Practices

Record the reason for each accepted dependency and run the scan against a freshly installed wheel.

---

## Package Boundary

### What It Owns

The facade owns installed metadata discovery, license normalization, pytest collection and reporting.

### Public API and Import Surfaces

Pytest loads the `license_gate` entry point. Downstream policy plugins can call `license_gate.accept_dependencies(config, names)`.

### Entry Points

<!-- readme-standards:begin entry-points -->
- `pytest11` → `license_gate` → `license_gate`
<!-- readme-standards:end entry-points -->

### Injected Dependencies

Pytest supplies the session configuration. The scanner reads distributions from the active interpreter.

### Protocol Consumers

The downstream Swarmauri adapter extends dependency policy through the pytest configuration hook.

### Extensions

Keep organization-specific exemptions in downstream plugins or explicitly supplied policy.

---

## Operations and Readiness

### Operational Requirements

Run in an isolated environment where the selected distribution and its dependency closure are installed.

### Health and Observability

Pytest reports each failed dependency with its version. Aggregate mode groups failures into one result.

### Security and Resource Limits

Use trusted package artifacts and execution environments. The scan reads metadata locally.

### Compatibility

The facade declares Python 3.10 through 3.14. Workspace governance uses Python 3.12 or later within that range.

---

## Verification

### Tests

Run `uv run --locked --all-packages pytest tests pkgs --pylicense-package=license-gate` from the repository root.

### Certification Status

Release certification is pending the shared closure gates.

### Evidence

Run the SSOT-linked cases with `uv run --locked ssot spec run-tests . --id spc:1000` from the root.

---

## FAQ

### Why

The original implementation bundled Swarmauri exceptions with general license checks. The facade makes independent adoption possible.

### How

An installed wheel exposes the pytest entry point. The downstream adapter registers additional dependency names for its own session.

### When

Switch consumers after verifying publication and a clean installation of the new distribution.

---

## Documentation and Related Packages

### More Documentation

Use `pytest --help` in the installed environment to inspect the pylicense options.

### Related Packages

The Swarmauri SDK maintains the downstream `swarmauri-tests-pylicense` distribution.

### Project Links

<!-- readme-standards:begin project-links -->
- [Documentation](https://github.com/groupsum/license-gate/blob/master/README.md#usage)
- [Issues](https://github.com/groupsum/license-gate/issues)
- [Release Evidence](https://github.com/groupsum/license-gate/tree/master/.ssot/releases)
- [Repository](https://github.com/groupsum/license-gate)
- [pypi: license-gate](https://pypi.org/project/license-gate/)
<!-- readme-standards:end project-links -->

---

## Contributing

### How to Contribute

Submit a pull request with a regression test covering the affected collection mode or metadata format.

### Development Setup

Run `uv sync --locked --all-packages` and use the root environment for pytest, Ruff and ty.

### Notes for Maintainers

Build the candidate using `uv build --package license-gate --no-sources` and verify the wheel outside the checkout.

---

## Governance

### Ownership and Decision Making

GroupSum maintains this repository. Changes to package behavior and governance go through review.

### Standards and Policies

The root index declares package ownership. The SSOT registry links governance requirements to executable tests.

### Lifecycle and Migration

The initial release retains the existing pylicense options and delegates Swarmauri-specific approvals to its downstream adapter.

---

## License and Attribution

### License

<!-- readme-standards:begin license -->
Licensed under `Apache-2.0`. See [LICENSE](https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/LICENSE).
<!-- readme-standards:end license -->

### Notices

<!-- readme-standards:begin notices -->
See [NOTICE](https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/NOTICE) for attribution.
<!-- readme-standards:end notices -->
