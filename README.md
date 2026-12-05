# License Gate

<!-- readme-standards:begin branding -->
<p align="center"><a href="https://github.com/groupsum/license-gate"><img src="https://github.com/groupsum/license-gate/blob/master/docs/assets/license-gate.png?raw=true" alt="License Gate logo" width="300"></a></p>
<p align="center"><strong>License Gate</strong></p>
<p align="center">License Gate development workspace</p>
<p align="center">
<a href="https://github.com/groupsum/license-gate/blob/master/pyproject.toml"><img alt="Workspace: uv" src="https://img.shields.io/static/v1?label=Workspace&amp;message=uv&amp;labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/pyproject.toml"><img alt="Workspace Python: &gt;=3.12,&lt;3.15" src="https://img.shields.io/static/v1?label=Workspace%20Python&amp;message=%3E%3D3.12%2C%3C3.15&amp;labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/static/v1?label=License&amp;message=Apache-2.0&amp;labelColor=292421&amp;color=994525"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/NOTICE"><img alt="Notice: attribution" src="https://img.shields.io/static/v1?label=Notice&amp;message=attribution&amp;labelColor=292421&amp;color=994525"></a>
</p>
<p align="center">
<a href="https://github.com/groupsum/license-gate/actions/workflows/ci.yml"><img alt="CI: workflow status" src="https://github.com/groupsum/license-gate/actions/workflows/ci.yml/badge.svg?branch=master"></a>
<a href="https://github.com/groupsum/license-gate/actions/workflows/ci.yml"><img alt="README standards: CI gate" src="https://img.shields.io/static/v1?label=README%20standards&amp;message=CI%20gate&amp;labelColor=292421&amp;color=67437E"></a>
<a href="https://github.com/groupsum/license-gate/blob/master/.ssot/registry.json"><img alt="Governance: repository policy" src="https://img.shields.io/static/v1?label=Governance&amp;message=repository%20policy&amp;labelColor=292421&amp;color=67437E"></a>
<a href="https://github.com/groupsum/license-gate/actions/workflows/ci.yml"><img alt="Evidence: test suite" src="https://img.shields.io/static/v1?label=Evidence&amp;message=test%20suite&amp;labelColor=292421&amp;color=67437E"></a>
</p>
<p align="center"><a href="#overview">Overview</a> · <a href="#packages">Packages</a> · <a href="#development-setup">Development Setup</a> · <a href="#validation">Validation</a> · <a href="#contributing">Contributing</a> · <a href="#governance">Governance</a> · <a href="#license-and-attribution">License and Attribution</a></p>
<!-- readme-standards:end branding -->

---

## Overview

License Gate is a pytest plugin that audits the dependency licenses of an installed Python distribution. This uv workspace develops and verifies the facade. The facade supports aggregate and per-dependency audits and configurable allow lists, disallow lists, and distribution exceptions.

<a name="installation"></a>
<a name="usage"></a>
<a name="common-workflows"></a>

To use the plugin in another project, see the [package installation guide](pkgs/070-facade/license-gate/README.md#installation) and the [pyproject.toml policy example](pkgs/070-facade/license-gate/README.md#common-workflows).

---

## Packages

<!-- readme-standards:begin workspace.members -->
| Member | Purpose | README | Registry |
| --- | --- | --- | --- |
| license-gate | Check installed Python dependency licenses through pytest | [README](https://github.com/groupsum/license-gate/blob/master/pkgs/070-facade/license-gate/README.md) | [pypi](https://pypi.org/project/license-gate/) |
<!-- readme-standards:end workspace.members -->

---

## Development Setup

Use uv and Python 3.12 through 3.14 for repository development. From the checkout root:

```bash
uv sync --locked --all-packages
```

The published facade supports Python 3.10 through 3.14. Use an isolated environment with the target wheel and its dependencies when verifying the license audit for a candidate.

---

## Validation

```bash
uv run --locked --all-packages pytest tests pkgs --pylicense-package=license-gate
uv run --locked readme-standards check --root . --all
uv run --locked --all-packages ssot spec run-tests . --id spc:1000
```

The [CI workflow](https://github.com/groupsum/license-gate/actions/workflows/ci.yml) runs the workspace tests and verifies installed artifacts across the facade's supported Python versions.

---

## Contributing

Submit a pull request with a regression test for changes to collection modes or supported metadata. For changes to release artifacts, build the facade with `uv build --package license-gate --no-sources` and verify the wheel outside the checkout.

---

## Governance

<a name="certification-status"></a>

GroupSum maintains the workspace. The [root catalog](index.toml) records package ownership and the [SSOT registry](.ssot/registry.json) links governance requirements to executable tests. See the [release records](.ssot/releases) for certification scope and PyPI delivery evidence. The Swarmauri SDK maintains its own downstream adapter and policy.

---

## License and Attribution

### License

<!-- readme-standards:begin license -->
Licensed under `Apache-2.0`. See [LICENSE](https://github.com/groupsum/license-gate/blob/master/LICENSE).
<!-- readme-standards:end license -->

### Notices

<!-- readme-standards:begin notices -->
See [NOTICE](https://github.com/groupsum/license-gate/blob/master/NOTICE) for attribution.
<!-- readme-standards:end notices -->
