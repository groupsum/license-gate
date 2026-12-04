# Run with License Gate installed.
set -eu
workdir=$(mktemp -d)
trap 'rm -f "$workdir/pyproject.toml"; rmdir "$workdir"' EXIT
cat > "$workdir/pyproject.toml" <<'TOML'
[dependency-groups]
test = ["pytest>=8", "license-gate"]

[tool.pytest.ini_options]
addopts = "--pylicense-package=license-gate --pylicense-mode=aggregate"
TOML
pytest -p no:cacheprovider -c "$workdir/pyproject.toml" "$workdir"
