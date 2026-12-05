# Configure License Gate in pyproject.toml

Install the target distribution and License Gate in the same environment. In a uv project, add License Gate and pytest from PyPI:

```bash
uv add --group test "pytest>=8" license-gate
```

Merge these entries into the consuming project's existing test group and pytest options.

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

The example audits License Gate itself. Replace the value of `--pylicense-package` with the installed distribution name you want to audit. In a virtual workspace select an installed member explicitly.

Run `uv run --group test pytest` from the project root. For an isolated wheel audit, install the target wheel and its runtime dependencies in the test environment first. Confirm the target is installed with `python -c "from importlib.metadata import version; print(version('license-gate'))"`, substituting its distribution name.

Aggregate mode emits one license case. Set `--pylicense-mode=parameterized` for individual dependency cases. The policy flags take comma-separated values. A disallowed license fails the audit even if it appears in the allow list. Each distribution in `--pylicense-accept-deps` bypasses the license checks. The example uses `packaging` to illustrate that exception. Keep exceptions narrowly scoped and document each reason. Run `pytest --help` for the supported policy options.
