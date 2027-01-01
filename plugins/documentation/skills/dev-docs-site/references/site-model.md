# Site Model

The default model both modes use, subject to the [repository rules](../SKILL.md#repository-rules). It reproduces the look and page anatomy of the Archivist documentation site, with a hierarchical navigation.

## Quality criteria

`edit` writes for these criteria; `review` scores them. A developer or contributor can rely on the site when:

| Criterion | The site meets it when |
|---|---|
| Clarity | Terms and examples are understandable; detail matches the complexity of the subject. |
| Reliability | Content matches the code; shipped, experimental, planned and obsolete are distinct; significant decisions are explained or linked. |
| Flow | Sections and steps follow a logical order without forcing the reader to backtrack. |
| Findability | Navigation, headings and links lead to the right information. |
| Onboarding | A newcomer reaches a first success and can recover from common problems. |
| Setup in the reader's environment | Prerequisites, configuration, hosting steps and expected results are enough to run or instantiate the application. |
| Develop and verify | A contributor can run, test and debug a change locally before opening a pull request. |
| Code orientation | A contributor understands the architecture and finds where to make a typical change. |
| Contribution process | Conventions, pull requests, CI, release and acceptance expectations are stated or linked. |
| Visual layout | Spacing, hierarchy and visuals make the pages readable and inviting to explore. |

A criterion applies only when the repository has something to document for it. A repository that defines no process or environment setup cannot be faulted for not inventing one; missing documentation of something that exists is a gap.

## Stack and layout

```text
<source>/
  conf.py              from templates/conf.py
  requirements.txt     from templates/requirements.txt (see "Build dependencies")
  index.md             from templates/index.md
  <page>.md            a section that is a single page
  <section>/index.md   from templates/section.md
  <section>/<article>.md
  _static/custom.css   from templates/custom.css, unchanged
  assets/<name>-workflow.svg   from templates/workflow.svg
  assets/<logo>.<png|svg>      copy of an existing project logo, if any
  _templates/page.html from templates/page.html (language switcher)
  _i18n/fr/            French translation of every page and asset (see "Languages")
  _checks/             check_translated_assets.py from scripts/, run by the workflow (publish=pages)
.github/workflows/pages.yml    from templates/pages.yml (publish=pages)
.gitignore             contains _build/
```

Sphinx + Furo + MyST (`colon_fence`, heading anchors level 3) + sphinx-design + sphinx-copybutton, with the theme options of the template: keyboard navigation, "edit this page" links to the repository, and a light/dark brand color pair. Derive the pair from the project logo, brand or app theme when there is one, keeping readable contrast; otherwise keep the template colors.

Without a logo, remove `html_logo`, `html_favicon` and the landing image block. Do not invent one.

## Publishing workflow

Only a site that cannot be built stops a deployment: the English or French build crashes or produces no home page. Missing or untranslated French pages and diagrams, page or image differences between languages, diagram structure differences and Sphinx warnings are reported as annotations and in the run summary, and the job continues, for pull requests too. So `pages.yml` builds without `-W` and runs checks in warn-only mode. This relaxes deployment only: edit and review still require what this model describes.

## Build dependencies

* Python repository with `pyproject.toml` and `uv.lock` at its root: add a `docs` dependency group with the pins of `templates/requirements.txt`, update the lock, and skip `requirements.txt`.
* Any other repository: keep `<source>/requirements.txt`. Add no Python project file to the repository.

## Information architecture

The navigation is a tree: section > article > sub-article, at most three levels. A section is a folder whose `index.md` introduces it and holds the hidden toctree of its articles. The outline below is a starting point, in this order: rename, merge, split or drop sections to fit the repository and the language of its ecosystem.

| Section | Include when | Typical articles |
|---|---|---|
| Overview | Concepts or system design need more than the landing page | Concepts; architecture (arc42 views: context, building blocks, runtime flows); glossary |
| Installation | The project can be installed or run | Quickstart; prerequisites; configuration options |
| Troubleshooting | There are verified symptoms | One page, or one article per area |
| One section per module | The repository has separable modules, services or packages with their own behavior | Purpose and usage; workflows; interfaces; internals; module-specific security. Group them under a `:caption:` toctree ("Modules") in `index.md`; every toctree after it needs its own caption |
| Reference | Public integration surfaces exist (library, CLI, HTTP API, MCP server, plugin) | One article per surface; for HTTP APIs, link the maintained OpenAPI contract |
| Security | The project handles identity, access, secrets or sensitive data | Identity and access; secrets; data protection; link to `SECURITY.md` |
| Infrastructure | Deployment, hosting or monitoring assets exist | Architecture of the deployment; one article per supported hosting option (for example Azure, Docker Compose, Proxmox); observability; resource sizing |
| Contributing | Always | Development setup; test and debug; code orientation; contribution process (conventions, pull requests, CI, release) |
| Decisions and requirements | Decision records or product requirements exist, or a significant decision needs explaining | MADR-style decision index; requirements with their status |

Rules:

* Create a page or a level only when it has substantive, verified content. No empty or placeholder page, and no invented hosting option, sizing figure or decision.
* Do not create a level or a page per category of information: headings separate categories inside a page. A section with a single article is a single page.
* Split a page when it serves different needs (learn, do a task, look up, understand: the Diátaxis distinction) or a reader must scroll past unrelated material.
* Planned content stays labelled as planned. A repository with only specifications documents intent, not a working product.
* Existing PRDs, decision records and design documents stay where they are: link to them, and summarize only what the reader needs, with their status.
* Keep one canonical place for each fact; link to it elsewhere.
* Order the landing cards and the root toctree the same way. File and folder names are short, lowercase and in English.

## Languages

Every documentation site is in English and French: public, private or unpublished, with or without Pages. English is the root language; there is no choice of primary language and no single-language variant.

* English pages live in `<source>/` and are served at the site root (`language = "en"`).
* French lives in `<source>/_i18n/fr/` and is served under `/fr/` in the same output.
* An existing site in one language, or with another root language, is completed or migrated on its next edit: the French content moves to `_i18n/fr/`, English takes the root. Published root URLs keep resolving but then serve English, and deep links to French anchors there stop matching; say so when handing over. A third language a site already has is kept and follows the same rules.
* The French tree mirrors the English one: same relative paths, file names, toctree entries and order, image and diagram references, and every file of `assets/` under the same name. `conf.py`, `_static/` and `_templates/` are shared, so nothing translatable goes in `_static/`.
* Translate everything a reader sees: prose, headings, card and toctree captions, admonitions, table text, `:alt:`, frontmatter, comments in examples, and the content of assets (diagram title, description and labels, screenshots with visible text, downloadable documents). Logos and text-free images are copied. Code, commands, option names, paths and quoted program output stay identical. Theme labels that Furo leaves in English ("On this page", "Next") are a known limitation: neither override them nor report them.
* A translated diagram (`*-workflow.svg`, or any SVG shown in a `figure`) keeps the same steps, branches, arrows and direction as the English one, and both match the code. Only text and the box sizes it needs may differ.
* Heading anchors differ between languages. Link within one language only; the switcher is the only way across.
* **Required for every newly generated site:** show small EN and FR flags alongside Furo's top-right page icons, never in a top banner. Keep them visible on mobile, including with no logo or view/edit icons. The controls have accessible names, a visible current-language indicator and keyboard focus. Their links open the same page in the other language, not the home page. Sphinx sets `<html lang>` from the build language. If scripts are disabled, the links remain usable below the page.
* A change to one language is incomplete until the other carries it.

## Page anatomy

Every page starts with `title` and `description` frontmatter (quote values containing `:`) and uses `##` for its first heading level. Do not add an `#` heading.

The anatomy below is written for a command-line tool. For a web, desktop or mobile app, keep the structure and replace commands with exact screen labels and steps, options with user actions or settings, and exit codes with visible error messages. A silent failure is worth stating. Each block applies to the page or article that carries that content. Heading names below are English labels: translate them in the French pages.

**`index.md`**, in order:

1. Centered logo, 240px.
2. Two or three sentences: what the project does and for whom.
3. Navigation grid `1 2 3 3`, gutter 3: one card per top-level section or page with emoji, title, `:link:`, `:link-type: doc` and one sentence.
4. `## What <project> does`: a second grid of about six unlinked feature cards, each a verb-led title and one sentence.
5. One section naming the habit a newcomer must know (for example "Preview before anything changes"), with a two-line command example when the project has a safe command and a real one (for an app, a local command and its production counterpart).
6. Hidden toctrees in navigation order.

**Section `index.md`**: one or two sentences saying what the section answers and where to start, then the hidden toctree.

**Quickstart** (`installation/quickstart.md`): `Requirements` bullets; numbered first run with the safe or read-only command first, an `important` admonition on what it does and does not change, then the real run (when the first run needs an install, make it step 1); `Next steps` bullets linking to other pages.

**Workflows**:

1. Opening sentence with the number of workflows, then a decision table `Your goal | Action | Workflow`.
2. An `important` admonition for the safety rule shared by all workflows.
3. One numbered `##` per workflow: purpose; SVG diagram in a `figure` with `:alt:` and caption; `### Options along the path` table `Stage | What happens | Related options`; commented command examples; caveats.
4. A closing section linking to configuration and safety pages.

**Configuration**: `Precedence` first, then `| Option | Default | Purpose |` (for committed config files, say "Value in repository" when that is not a built-in default), environment variables, examples.

**Troubleshooting**: one `##` per observable symptom ("The command did not change anything"), with cause and fix; an exit code or error table; a closing `Still blocked` section saying what to include in an issue.

**Contributing** (one page, or a section when it is long):

1. `Development setup`: clone, run, help and test commands, with what the first run creates.
2. `Test and debug`: how to verify a change, and what fixtures or mocks protect the developer's machine.
3. `Code orientation`: `| Package | Responsibility |` table from the real source tree, one sentence stating the direction of dependencies, and where to make common changes when the code shows a repeatable path.
4. `Contribution process`: conventions, pull requests, what CI runs, release and acceptance, as far as the repository defines them.
5. `Contributor reference`: links to the repository's CONTRIBUTING file and issues.

## Writing style

Short sentences, second person, task-first headings. Tables for options and comparisons, admonitions for warnings, fenced blocks tagged with their language (`text` for output). State defaults and destructive effects plainly. Link pages with relative `.md` links and repository files with absolute host URLs. Heading anchors keep accents (`configuration.md#gérer-les-dates`).

## Diagrams

One hand-written SVG per workflow, starting from `templates/workflow.svg`:

* width 960, height fitted to the content, rounded light background;
* `role="img"`, `<title>` and a `<desc>` that tells the whole flow including branches;
* numbered heading with an accent bar in the light brand color (a different accent per diagram is fine);
* top-to-bottom cards and arrows, side-by-side cards for branches (split with `M480 440 V468 H254 V495` and `M480 468 H706 V495`, then merge back only when the flow continues); highlighted cards for defaults and safety gates; options in monospace;
* every box and branch matches code behavior; text stays inside its card (about 9px per character at 19px).

Diagrams live in `<source>/assets/`, with their French version under the same name in `<source>/_i18n/fr/assets/`; reference them with a relative path from the page (`../assets/...` inside a section).
