# Edit Mode

Template and script paths are relative to the skill folder. Resolve them to absolute paths before running anything from the target repository.

## 1. Inspect

* Find an existing site: a `conf.py`, `mkdocs.yml`, `docusaurus.config.*` or Pages workflow. A site on this model is updated in place. A site on another tool is not replaced without the user's approval.
* Read, in this order: README and CONTRIBUTING (leads), manifests and lock files, entry points, the source tree, configuration loading, tests, CI workflows, container and deployment files, logo and license.
* Run only harmless commands to confirm behavior (`--help`, `--version`, listing tests). Nothing that writes user data, calls external services or needs secrets. These commands execute project code: skip them in a repository the user does not trust, and run its test suite only with the user's approval.

## 2. Plan

Before writing, note for each selected page the files that prove its content, and which pages are omitted and why. Keep this map out of the site.

## 3. Scaffold

Copy the templates into the layout of [site-model.md](site-model.md) and replace every `{{PLACEHOLDER}}`:

| Placeholder | Value |
|---|---|
| `{{PROJECT_NAME}}`, `{{AUTHOR}}`, `{{DESCRIPTION}}` | From the manifest, license or repository; author falls back to the repository owner |
| `{{LANG}}` | Two-letter site language |
| `{{REPO_URL}}`, `{{DEFAULT_BRANCH}}` | From `git remote` and the default branch; `REPO_URL` is the `https://` web URL ending with `/` |
| `{{SOURCE_DIR}}` | Site source folder, without trailing slash |

Any other placeholder in a template is content you write from the page map.

Delete the optional blocks named in the template comments (logo, edit links, then the comments themselves). In `pages.yml`, keep the lines of the chosen dependency variant and delete those marked for the other. Match `paths:` to the files that really affect the build. With `publish=none`, create no workflow. If a Pages workflow already publishes something else, do not overwrite it; report the conflict.

Append `_build/` to `.gitignore` only when nothing there already ignores it.

## 4. Write

Write the pages from the map, then `index.md` cards and toctree. Translate headings and template text into the site language; keep code, option names and file names as they are.

When updating, compare the existing pages with the current code (and the commits since the pages last changed), edit only what drifted or was requested, and preserve human-written passages that are still true.

## 5. Verify

From the repository root, build strictly into a temporary folder outside the repository:

```powershell
uv run --no-project --with-requirements <source>/requirements.txt sphinx-build -E -a -W --keep-going -b html <source> <temp-dir>
python <skill-dir>/scripts/check_site.py <source> --repo .
python <skill-dir>/scripts/check_links.py <temp-dir> --base-url <publication-url>
```

Omit `--base-url` for a site that is not published.
With a `docs` dependency group, replace the first line's runner with `uv run --frozen --no-default-groups --group docs`. Without `uv`, install the requirements in a temporary virtual environment.

Fix every build warning and check error at its source; never drop `-W` or add warning suppressions to pass. If the build cannot run (no network, no Python), report it as not verified. Likewise, report project tests or commands you could not run (missing dependencies) as unverified; do not install the project to run them without approval.

Then dispatch a fresh read-only subagent, when available, to follow [review-mode.md](review-mode.md) with `issue=none` on the result; give it the absolute paths of the skill folder and target. Otherwise follow it yourself and say the review was not independent. Verify the findings, fix the confirmed ones once, and rebuild.

## 6. Hand over

Give the local preview command (`python -m http.server --bind 127.0.0.1 --directory <temp-dir>`) and, for `publish=pages`, the manual step: repository Settings > Pages > Source: GitHub Actions. Remove temporary folders you no longer need. Commit only if asked.
