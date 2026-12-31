# Review Mode

Read-only: do not edit, format, install into or lock anything in the target. Build output and tool environments go to temporary folders outside the repository.

## 1. Mechanical checks

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
python <skill-dir>/scripts/check_site.py <source> --repo .
uv run --no-project --with-requirements <source>/requirements.txt sphinx-build -E -a -W --keep-going -b html <source> <temp-dir>
```

Sphinx executes `conf.py` and the install runs whatever the requirements name. Read both first: do not build when `conf.py` does more than assign settings, or the requirements contain URLs, local paths or packages unrelated to the documentation stack; report it instead. Without `<source>/requirements.txt` (dependency group), pass each package of the group as a quoted `--with "furo>=2025.12.19"` argument so that no environment or lock file changes. A check that cannot run is reported as not run, never as passed.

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
| Blocker | Build fails, secret exposed, or an instruction that causes unintended or unwarned damage |
| Major | False or missing information that misleads a reader, or a model element absent |
| Minor | Clarity, style or polish |

For each finding: severity, page and line, what is wrong, evidence (`path:line` in the code or the model section), and the fix. For missing information, cite the page where it belongs. Do not report preferences the model does not require.

Verdict: `Blocked` when the site or code cannot be assessed; else `Revise` when any Blocker or Major remains or a check in section 1 failed; else `Pass`. List the checks run, not run, and the claims you could not verify.
