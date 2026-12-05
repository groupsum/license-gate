# Run with License Gate installed.
set -eu
workdir=$(mktemp -d)
trap 'rm -f "$workdir/pyproject.toml"; rmdir "$workdir"' EXIT
cp "$(dirname "$0")/usage.toml" "$workdir/pyproject.toml"
pytest -p no:cacheprovider -c "$workdir/pyproject.toml" "$workdir"
