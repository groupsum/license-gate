# Contributing to License Gate

Identify the distribution, collection mode and relevant license metadata.
Include a minimal policy and the expected decision. Use synthetic package
names and metadata if your dependency list is private.

## Set up and test

Use uv with Python 3.12 through 3.14. Run from the workspace root.

```sh
uv sync --locked --all-packages
uv run --locked --all-packages pytest tests pkgs --pylicense-package=license-gate
uv run --locked readme-standards check --root . --all
uv run --locked --all-packages ssot spec run-tests . --id spc:1000
```

Add regression tests for collection modes and metadata changes. The
[facade tests](tests/governance/test_facade.py) are a starting point.
Explain any change to which dependencies pass or fail the audit.

For release artifact changes, run `uv build --package license-gate --no-sources`
and verify the wheel outside the checkout in a clean environment with
the target distribution and pytest installed.

## Shared contribution workflow

See the [Groupsum contribution guide](https://github.com/groupsum/.github/blob/master/CONTRIBUTING.md)
for finding a task and opening a pull request. Follow the local instructions
above for this repository. The discovery question is optional.
