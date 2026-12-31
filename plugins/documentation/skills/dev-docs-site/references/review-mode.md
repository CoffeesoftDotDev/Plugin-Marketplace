# Review Mode

The review never changes the site or the repository: do not edit, format, install into or lock anything in the target. Build output and tool environments go to temporary folders outside the repository. Its only external write is the corrective issue of section 5.

## 1. Mechanical checks

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
python <skill-dir>/scripts/check_site.py <source> --repo .
uv run --no-project --with-requirements <source>/requirements.txt sphinx-build -E -a -W --keep-going -b html <source> <temp-dir>
```

Sphinx executes `conf.py` and the install runs whatever the requirements name. Read both first: do not build when `conf.py` does more than assign settings, or the requirements contain URLs, local paths or packages unrelated to the documentation stack; report it instead. Without `<source>/requirements.txt` (dependency group), pass each package of the group as a quoted `--with "furo>=2025.12.19"` argument so that no environment or lock file changes. A check that cannot run is reported as not run, never as passed.

Then check the links of the **built** site (navigation, sidebar, page contents, cards, images and every `#anchor`) under the path where it is published:

```powershell
python <skill-dir>/scripts/check_links.py <temp-dir> --base-url <publication-url> --external
```

* `<publication-url>`: the site is **published** only when `gh api repos/<owner>/<repo>/pages --jq .html_url` returns one; use it. For `publish=pages` with Pages not yet enabled, use `https://<owner>.github.io/<repo>/` to resolve paths and report Pages as not enabled, which is not a broken site. Omit `--base-url` otherwise.
* `--private`: URL prefixes that need authentication, such as a repository on another host that is not public.
* `BROKEN` is a confirmed failure. `INCONCLUSIVE` (authentication, rate limit, server error, network, any `github.com` 404) is not: verify it with `gh api` or a browser tool, and count it as broken only when authenticated access confirms it, else list it as unverified. An "edit" or "view this page" link to a file not yet on the default branch is unverified, not broken.
* `--external` requests URLs written in the site. Anchors on external pages are not checked.

For a published site, also confirm that the publication URL answers and that the latest completed Pages run on the default branch (ignore pull request and cancelled runs) succeeded. Otherwise the documentation is not functional.

## 2. Accuracy

Derive the truth from the code first, then compare. Check each of:

* commands, flags, environment variables, defaults and precedence against the argument parser and configuration loader;
* requirements and versions against manifests;
* workflow steps, branches and safety claims against the control flow, including each SVG box and its `<desc>`;
* architecture table and dependency direction against imports;
* test and CI statements against test configuration and workflow files.

Also look for what is **missing**: entry points, options, environment variables, interfaces or destructive effects that the code has and the site does not.

## 3. Model conformance and reader experience

Against [site-model.md](site-model.md): page set and omissions, landing page anatomy, page anatomy, style, diagrams, theme settings and publishing workflow. Then check that a newcomer can reach a first successful run and find where to make a change.

Flag leaked secrets or personal data, copied Archivist content, and any change to the repository's pre-existing documentation (compare the working tree with `HEAD`, and the branch with the default branch).

## 4. Report

| Severity | Meaning |
|---|---|
| Blocker | Build fails, site unreachable or not deployable, secret exposed, or an instruction that causes unintended or unwarned damage |
| Major | False or missing information that misleads a reader, a confirmed broken link or anchor, or a model element absent |
| Minor | Clarity, style or polish |

For each finding: severity, page and line, what is wrong, evidence (`path:line` in the code or the model section), and the fix. For missing information, cite the page where it belongs. Do not report preferences the model does not require.

Verdict: `Blocked` when the site or code cannot be assessed; else `Revise` when any Blocker or Major remains or a check in section 1 failed; else `Pass`. List the checks run, not run, and the claims you could not verify.

## 5. Corrective issue

Required when the documentation is **not functional**: the strict build fails, a link or anchor is confirmed broken, or the published site or its deployment fails. Other findings stay in the report. Inconclusive checks never justify an issue.

Do not create it, and put the drafted title and body in the report with the reason, when:

* `issue=none`, or the caller only wants a report (including the review inside `mode=edit`);
* the target is a test, temporary or disposable copy;
* the broken content is not on the remote default branch, so Copilot could not fix it;
* there is no GitHub remote, issues are disabled, or `gh repo view <owner>/<repo> --json viewerPermission` is not `WRITE`, `MAINTAIN` or `ADMIN`.

Otherwise:

1. Reuse only your own open issue: `gh issue list -R <owner>/<repo> --state open --author "@me" --search "dev-docs-site:review in:body" --json number,url,body,comments,assignees`. The marker alone is not trusted: skip an issue with comments from people without write access. When it lacks a failure, add it to the body with `gh issue edit --body-file`, not as a comment.
2. Else create one. The body holds the marker `<!-- dev-docs-site:review -->`, the reviewed commit, each failure (page, link, expected target, command and output), and acceptance criteria: strict build, `check_site.py` and `check_links.py` report no error, and a published site answers. Never include secrets or secret findings.
3. Assign Copilot: `gh issue edit <number> -R <owner>/<repo> --add-assignee "@copilot"`, then read `assignees` back. Copilot does not see later body edits: after adding failures to an assigned issue, remove and add the assignment again only if it has no open pull request; else report that the new failures were not delivered to it.

Report the issue URL and whether Copilot is assigned. If creation or assignment fails or is not permitted, say so explicitly with the error; never report it as done.
