#!/usr/bin/env bash
# Build the public MkDocs site for GitHub Pages.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

if ! python3 -c 'import mkdocs, material' 2>/dev/null; then
	printf '%s\n' 'Install the site dependencies with python3 -m pip install -r pip_requirements.txt.' >&2
	exit 1
fi

python3 -m mkdocs build
touch dist/.nojekyll
test -s dist/index.html
printf '%s\n' 'Built dist/ for GitHub Pages.'
