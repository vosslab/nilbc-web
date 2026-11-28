# GitHub Pages style

> This file is vendored. Local changes can and will be overwritten by propagation.

This guide owns the GitHub Pages deployment contract for repositories with
`REPO_TYPE=githubpages`. It complements `docs/TYPESCRIPT_STYLE.md`,
which owns local TypeScript maintenance.

## Build and upload with Pages

Run release verification locally before pushing. Once the repository owner activates the
workflow, Pages installs the site's dependencies, builds the site, uploads the artifact,
and publishes it after the upload succeeds.

- Use the project's dependency refresh process. Complete the project's
  local release checks for types, lint, relevant test suites, and the production build before
  pushing to GitHub.
- For the standard Node Pages seed, run `./check_codebase.sh` locally.
  Run `./build_github_pages.sh` for the published site.
  Run `./run_playwright_tests.sh` when the project has browser tests.
- For a Node build, commit the reviewed `package.json` and `package-lock.json` together
  and run `npm ci --no-audit` in the workflow. For MkDocs, install the committed Python
  requirements in the workflow.
- Run `./build_github_pages.sh`, upload `dist/`, and deploy the uploaded artifact.
- Keep the workflow gates limited to installing dependencies, building the site,
  and producing the required artifact. Run tests, lint, and strict content validation locally.

Choose the workflow runtime for the project's build tools. Verify a runtime change
with the production build and the relevant local checks.

## Set up Pages manually

Keep the inactive `deploy-pages.yml` template at the repository root during site work.
Prepare it for the site's build and leave activation to the repository owner.

1. In the repository's Pages settings, select **GitHub Actions** as the publishing source.
2. Add the reviewed template at `.github/workflows/deploy-pages.yml`.
3. Push the workflow to the default branch, then check the deployment and open the public URL.

When the repository already has an active workflow, use its existing setup for intentional
deployment changes. Adapt its install, build, upload, and deploy steps to the site's build.

Leave GitHub's defaults and the repository's existing Dependabot setup unchanged;
this template does not provide or recommend a replacement configuration.

## Build contract

`build_github_pages.sh` writes the complete publishable site to `dist/`. It must
use installed local tools, verify the site's required output, and leave
`dist/index.html` ready for the Pages artifact action. The standard Node seed also
checks its `dist/main.js` entry point. MkDocs emits its own pages and assets.
