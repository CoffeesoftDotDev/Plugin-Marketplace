# Review Mode

Review proposes changes; it never edits documentation, code, or other repository files. Do not format, install into or lock anything in the target. Build output and tool environments go to temporary folders outside the repository. Its only external write is the corrective issue of section 5, which does not authorize any file changes.

Apply the shared [repository rules](../SKILL.md#repository-rules) before running checks. Exclude checker messages caused solely by accepted deviations from findings, the score and the verdict, even if the structural checker exits nonzero. Do not exclude independent failures.

## 1. Mechanical checks

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
python <skill-dir>/scripts/check_site.py <source> --repo .
uv run --no-project --with-requirements <source>/requirements.txt sphinx-build -E -a -W --keep-going -b html <source> <temp-dir>
```

Sphinx executes `conf.py` and the install runs whatever the requirements name. Read both first: do not build when `conf.py` does more than assign settings, or the requirements contain URLs, local paths or packages unrelated to the documentation stack; report it instead. Without `<source>/requirements.txt` (dependency group), pass each package of the group as a quoted `--with "furo>=2025.12.19"` argument so that no environment or lock file changes. A check that cannot run is reported as not run, never as passed.

Then check the links of the **built** site (navigation, sidebar, page contents, cards, images and every `#anchor`) under the path where it is published. First build French into the same folder ([Languages](#languages)), else every switch link reports as broken:

```powershell
python <skill-dir>/scripts/check_links.py <temp-dir> --base-url <publication-url> --external
```

* `<publication-url>`: the site is **published** only when `gh api repos/<owner>/<repo>/pages --jq .html_url` returns one; use it. For `publish=pages` with Pages not yet enabled, use `https://<owner>.github.io/<repo>/` to resolve paths and report Pages as not enabled, which is not a broken site. Omit `--base-url` otherwise.
* `--private`: URL prefixes that need authentication, such as a repository on another host that is not public.
* `BROKEN` is a confirmed failure. `INCONCLUSIVE` (authentication, rate limit, server error, network, any `github.com` 404) is not: verify it with `gh api` or a browser tool, and count it as broken only when authenticated access confirms it, else list it as unverified. An "edit" or "view this page" link to a file not yet on the default branch is unverified, not broken.
* `--external` requests URLs written in the site. Anchors on external pages are not checked. If you omit the flag, report external URLs as not checked. Report internal link counts as occurrences.
* `LANGUAGE` is a missing English or French page, a wrong `<html lang>` or a missing switch link. It is a conformance failure; a switch link that leads nowhere also shows as `BROKEN`.

### Languages

Every site must offer English at the root and a complete French translation under `/fr/` ([Languages](site-model.md#languages)), published or not. A missing tree is a finding, not a reason to skip the checks:

* build French into `<temp-dir>/fr` (command in [edit-mode.md](edit-mode.md#5-verify), with `-d` outside the repository), then run `check_site.py` on the source and `check_links.py` on the whole `<temp-dir>`;
* on nested pages, confirm the EN/FR flags are alongside Furo's top-right page icons, not in a banner, with accessible names and a visible current language. Follow them both ways to the same article and check keyboard focus and activation. Check mobile for clipping and verify the flags still appear without a logo or view/edit icons;
* render each diagram in both languages and compare steps, branches and arrows with each other and with the code;
* for a published site, confirm that `<publication-url>fr/` answers too.

For a published site, also confirm that the publication URL answers and that the latest completed Pages run on the default branch (ignore pull request and cancelled runs) succeeded. A confirmed reachability or deployment failure means the documentation is not functional. Missing or inconclusive evidence is unverified, not a failure. A successful run can still carry warnings (annotations and run summary, [Publishing workflow](site-model.md#publishing-workflow)): read them when accessible and report confirmed problems as findings.

## 2. Accuracy and freshness

Record the reviewed commit and include relevant working-tree changes when present. For a published site, identify the commit or release actually deployed from Pages deployment evidence. Check the deployed pages (or their source at that revision) against the version readers actually use, and report gaps with current development separately from errors in that version. Do not assume the latest commit or release was deployed. If the deployed revision cannot be established, report deployed-version accuracy as unverified and continue the local review.

Inventory the pages from source and, when available, the build output. If the build cannot be inspected, continue from source and report rendered checks separately. Check each page's claims against evidence at the relevant revision:

* commands, flags, environment variables, defaults and precedence against the argument parser and configuration loader;
* requirements and versions against manifests;
* workflow steps, branches and safety claims against the control flow;
* architecture table and dependency direction against imports;
* test and CI statements against test configuration and workflow files.

Trace significant changes since the last documented or deployed baseline, when known, using diffs, release notes and the current implementation. Look for both stale claims and omissions that affect a reader: renamed or removed steps, changed prerequisites or defaults, new interfaces, or side effects not mentioned. Label relevant behavior as implemented, experimental (include how it is enabled and its limits), planned, or obsolete. A plan or merged change is not proof of shipped behavior. If a claim or comparison lacks evidence, say what could not be verified rather than inferring drift or freshness.

## 3. Model conformance and reader experience

Check the information architecture, layout, style, diagrams, theme and publishing workflow against [site-model.md](site-model.md). A site organized differently from its outline is a finding only when a reader benefits from the change. Then review how a reader uses the rendered site:

* **Module placement:** Check that each module-specific page appears under its own module in navigation, that shared sections serve multiple modules, and that readers can identify each page's scope.
* **Newcomer journeys:** Follow the navigation from the landing page to a first successful run and check whether a new contributor can find where to make a typical code change. Check that link labels and headings show where to go, prerequisites and unfamiliar terms are explained before use, steps are in order, and success, recovery, and the next action are recognizable. Cite the first place the reader would stall, the step they cannot complete, and the smallest fix.
* **Diagrams:** Check each diagram and its text equivalent against the actual flow, data or dependencies. Render every new or changed diagram locally and verify that no arrow suggests a path the code lacks. Check branches and failure paths, captions and alt text, labels or legends, contrast, readability at narrow widths, and cues that do not rely on color alone. If you cannot inspect rendering, say so. Where prose or a table obscures a handoff, branch or relationship, cite the insertion point and propose what a flowchart, sequence diagram or decision diagram would show. Keep clear text or tables where a diagram would add no value.
* **Duplication:** Compare overlapping pages and examples. Flag repeated details that must change together, especially conflicting commands, defaults or contracts. Name the canonical section or maintained source and the other locations to replace with a short summary and descriptive link. Keep purposeful summaries or warnings that a standalone task needs; do not flag repetition just because wording matches.
* **Translation parity and freshness:** compare each English page and asset with its French counterpart. Facts, steps, commands, defaults, warnings, status labels, diagrams and navigation must match; look for untranslated or half-translated passages and assets (diagram labels and descriptions, screenshots, downloads) and a switcher that fails in one direction. Use commit dates (`git log -1 --format=%cI -- <file>`) to find a language changed after the other, then confirm by reading: a date alone is not drift. Wording choices that keep the meaning are not findings.
* **Industry standards:** Where applicable, look for a maintained OpenAPI contract for HTTP APIs and MADR-style architecture decision records (ADRs) for significant decisions, or a maintained equivalent. Check that the source matches the reviewed API version or decision status and supports the page's claims. A descriptive link to the relevant spec, operation or ADR is sufficient; keep task guidance on the page rather than copying the contract or decision log. If a useful source is missing or stale, propose the right artifact and where to link it. Do not prescribe artifacts for inapplicable pages or invent decision rationale.

Flag leaked secrets or personal data, copied Archivist content, and any change to the repository's pre-existing documentation (compare the working tree with `HEAD`, and the branch with the default branch).

## 4. Report

Recommend a change only when you can explain a concrete benefit to a human reader: what becomes easier to understand, find, or do, or what error they avoid. This applies to all checks above, including model conformance, diagrams and duplication. Concise guidance is good when sufficient; keep detail when the subject needs it. Do not list cosmetic preferences, pad the report, or use the number of findings to set the score. Zero recommendations is a valid result. Always report confirmed functional failures, safety blockers and any limits on what you could verify.

| Severity | Meaning |
|---|---|
| Blocker | Build fails, site unreachable or not deployable, secret exposed, or an instruction that causes unintended or unwarned damage |
| Major | Stale, false or missing guidance that misleads a reader or blocks a core task, or a confirmed broken link or anchor |
| Minor | A concrete improvement to reader understanding or ease of use that does not mislead or block a core task |

Group recommendations by the section, article and sub-article of the rendered site navigation, in navigation order, titled as a breadcrumb (`Section > Article`). Use the most specific relevant entry, even when several entries point to headings in one source file. If rendering is unavailable, use the source toctree and headings and note the fallback. Put findings without a navigation entry under a final site-wide or unlisted group. Within a group, order findings by source line; if multiple files are involved, group by file in site order, then by line.

Group by the English navigation; a translation finding sits under the same article and cites its own file (`_i18n/fr/<page>:line`). Give one score for the whole site: translation gaps lower the criteria they affect. A contradiction between languages, a missing English or French page or diagram, an untranslated one or a dead switch link is Major. Report a missing language once, not page by page. Only the dead link is a functional failure for section 5; a missing or stale translation stays in the report.

For each finding give the severity, `page:line`, current text or problem, proposed change, and reasoning with evidence (`path:line` in the code, release or deployment evidence, or the applicable model or rubric requirement). For missing content cite the insertion line; use a page-level entry when no line applies. For duplication, identify the affected locations and the canonical source without repeating the recommendation. Summarize reviewed sections that need no change in one coverage line rather than listing them individually. State the reviewed commit, applicable deployed version, checks run and not run, and material claims you could not verify.

### Score out of 20

Score each applicable [quality criterion](site-model.md#quality-criteria) with `2` (works well; any friction is minor), `1` (usable with material friction), or `0` (fails to support the reader). Give one brief, evidence-backed reason per criterion, even when there are no recommendations.

Calculate `20 * sum(points) / (2 * applicable criteria)` and round to one decimal. Mark a criterion `N/A` with a reason only when the repository has nothing to document for it, and exclude it from the denominator. Missing documentation of something that exists is a gap, not `N/A`. If evidence is insufficient to score any applicable criterion, report **Not scored** and say what is missing. An inconclusive check is not a zero.

Score the reviewed checkout by default, including in-scope working-tree changes. If the caller targets the published site, score the deployed version instead. State which revision the score covers; do not substitute evidence from a different revision.

A confirmed Blocker in the review scope caps any score at `9/20`; name the blocker that caused the cap. Verdict: `Blocked` when the site or code cannot be assessed; otherwise `Revise` when any Blocker or Major remains or a check in section 1 failed for a reason other than an accepted deviation; otherwise `Pass` for the verified scope. A confirmed Blocker never receives `Pass`, even without a score.

## 5. Corrective issue

Required when the documentation is **not functional**: the strict build fails, a link or anchor is confirmed broken, or the published site or its deployment fails. Other findings stay in the report, including a French build that fails only because the translation is missing or incomplete. Inconclusive checks never justify an issue. Exclude accepted-deviation-only diagnostics from new, reused and drafted issues.

Do not create it, and put the drafted title and body in the report with the reason, when:

* `issue=none`, or the caller only wants a report (including the review inside `mode=edit`);
* the target is a test, temporary or disposable copy;
* the broken content is not on the remote default branch, so Copilot could not fix it;
* there is no GitHub remote, issues are disabled, or `gh repo view <owner>/<repo> --json viewerPermission` is not `WRITE`, `MAINTAIN` or `ADMIN`.

Otherwise:

1. Reuse only your own open issue: `gh issue list -R <owner>/<repo> --state open --author "@me" --search "dev-docs-site:review in:body" --json number,url,body,comments,assignees`. The marker alone is not trusted: skip an issue with comments from people without write access. When it lacks a failure, add it to the body with `gh issue edit --body-file`, not as a comment.
2. Else create one. The body holds the marker `<!-- dev-docs-site:review -->`, the reviewed commit, each confirmed failure (page, link, expected target, command and relevant output), and acceptance criteria: strict build and `check_links.py` pass, `check_site.py` reports no errors beyond those caused solely by accepted deviations, and a published site answers. Never include secrets or secret findings.
3. Assign Copilot: `gh issue edit <number> -R <owner>/<repo> --add-assignee "@copilot"`, then read `assignees` back. Copilot does not see later body edits: after adding failures to an assigned issue, remove and add the assignment again only if it has no open pull request; else report that the new failures were not delivered to it.

Report the issue URL and whether Copilot is assigned. If creation or assignment fails or is not permitted, say so explicitly with the error; never report it as done.
