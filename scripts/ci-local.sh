#!/bin/bash
set -euo pipefail

echo "=== Running Local CI ==="
echo ""

echo "[1/4] Running ansible-lint..."
poetry run ansible-lint

echo ""
echo "[2/4] Running yamllint..."
poetry run yamllint .

echo ""
echo "[3/4] Running pre-commit hooks..."
poetry run pre-commit run --all-files

echo ""
echo "[4/4] Running Molecule tests for all roles..."
if [ ! -d "roles" ] || [ -z "$(ls -A roles/ 2>/dev/null)" ]; then
    echo "No roles found, skipping Molecule tests"
else
    for role_dir in roles/*/; do
        role=$(basename "$role_dir")
        echo ""
        echo "--- Testing role: $role ---"
        cd "$role_dir"
        poetry run molecule test
        cd - > /dev/null
    done
fi

echo ""
echo "=== All checks passed ==="
