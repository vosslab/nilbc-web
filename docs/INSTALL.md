# Install

This repository builds the Northern Illinois Brick Club's GitHub Pages site with MkDocs.
Installing it prepares a local Python environment to build and preview the published `dist/` site.

## Requirements

- Bash, because `source_me.sh` configures the repository Python environment.
- Python 3.12, as used by the documented local-preview workflow.
- The Python packages pinned in `pip_requirements.txt`.
- Node.js and npm only for Playwright browser tests.

## Install steps

From the repository root, install the site dependencies for the Python interpreter that will build
the site.

```bash
source source_me.sh
python3 -m pip install -r pip_requirements.txt
```

Install the optional browser-test dependencies only when you need to run Playwright checks.

```bash
./devel/setup_typescript.sh
./devel/setup_playwright.sh
```

The second command installs Chromium and Firefox after the npm dependencies are present.

## Verify install

Confirm that the site builder and its Material theme are importable.

```bash
source source_me.sh
python3 -c "import mkdocs, material; print('MkDocs and Material are available.')"
```

## Next steps

- Start a local Pages-style preview with [USAGE.md](USAGE.md).
- Edit shows, photos, map data, and other content with [SITE_MAINTENANCE.md](SITE_MAINTENANCE.md).
- Run browser checks through [PLAYWRIGHT_USAGE.md](PLAYWRIGHT_USAGE.md).

## Known gaps

- Verify setup on a clean Linux checkout before documenting platform-specific install steps.
