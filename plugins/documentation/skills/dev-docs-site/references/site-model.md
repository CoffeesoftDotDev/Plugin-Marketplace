# Site Model

The contract both modes use. It reproduces the Archivist documentation site.

## Stack and layout

```text
<source>/
  conf.py              from templates/conf.py
  requirements.txt     from templates/requirements.txt (see "Build dependencies")
  index.md             from templates/index.md
  <page>.md
  _static/custom.css   from templates/custom.css, unchanged
  assets/<name>-workflow.svg   from templates/workflow.svg
  assets/<logo>.<png|svg>      copy of an existing project logo, if any
.github/workflows/pages.yml    from templates/pages.yml (publish=pages)
.gitignore             contains _build/
```

Sphinx + Furo + MyST (`colon_fence`, heading anchors level 3) + sphinx-design + sphinx-copybutton, with the theme options of the template: keyboard navigation, "edit this page" links to the repository, and a light/dark brand color pair. Derive the pair from the project logo, brand or app theme when there is one, keeping readable contrast; otherwise keep the template colors.

Without a logo, remove `html_logo`, `html_favicon` and the landing image block. Do not invent one.

## Build dependencies

* Python repository with `pyproject.toml` and `uv.lock`: add a `docs` dependency group with the pins of `templates/requirements.txt`, update the lock, and skip `requirements.txt`.
* Any other repository: keep `<source>/requirements.txt`. Add no Python project file to the repository.

## Page set

Include a page only when the code gives it real content. Keep this order in the toctree and in the landing cards.

| Page | Include | Content |
|---|---|---|
| `getting-started.md` | Always | Requirements; shortest safe first run; install; next steps |
| `workflows.md` | The project has user-visible or runtime flows | Choose and understand each flow |
| `usage.md` | Behavior needs more than the workflows page | Detailed behavior, limits, outputs, recipes |
| `configuration.md` | Options, environment variables or config files exist | Precedence; every setting with default and purpose; examples |
| `<interface>.md` | One per public integration surface (library API, HTTP API, MCP server, plugin) | Contract, example, errors, limits |
| `<deployment>.md` | Container, cloud, packaging or publish assets or commands exist (`docker.md`, `deployment.md`) | Build, run, permissions |
| `troubleshooting.md` | Always | Symptoms and fixes |
| `contributing.md` | Always | Development setup, tests, architecture, CI, contributor links |

Planning, design or decision documents that the user wants on the site go in a second hidden toctree with a `:caption:`. Existing ones stay where they are: link to them on the repository host.

For a large codebase where the architecture no longer fits in `contributing.md`, an `architecture.md` page may precede it. This extends the model, so say so in the response.

## Page anatomy

Every page starts with `title` and `description` frontmatter (quote values containing `:`) and uses `##` for its first heading level. Do not add an `#` heading.

The anatomy below is written for a command-line tool. For a web, desktop or mobile app, keep the structure and replace commands with exact screen labels and steps, options with user actions or settings, and exit codes with visible error messages. A silent failure is worth stating.

**`index.md`**, in order:

1. Centered logo, 240px.
2. Two or three sentences: what the project does and for whom.
3. Navigation grid `1 2 3 3`, gutter 3: one card per page with emoji, title, `:link:`, `:link-type: doc` and one sentence.
4. `## What <project> does`: a second grid of about six unlinked feature cards, each a verb-led title and one sentence.
5. One section naming the habit a newcomer must know (for example "Preview before anything changes"), with a two-line command example when the project has a safe command and a real one (for an app, a local command and its production counterpart).
6. Hidden toctree in page order.

**`getting-started.md`**: `Requirements` bullets; numbered first run with the safe or read-only command first, an `important` admonition on what it does and does not change, then the real run (when the first run needs an install, make it step 1); `Install`; `Next steps` bullets linking to other pages.

**`workflows.md`**:

1. Opening sentence with the number of workflows, then a decision table `Your goal | Action | Workflow`.
2. An `important` admonition for the safety rule shared by all workflows.
3. One numbered `##` per workflow: purpose; SVG diagram in a `figure` with `:alt:` and caption; `### Options along the path` table `Stage | What happens | Related options`; commented command examples; caveats.
4. `## Shared safety and configuration`, linking to `usage.md` and `configuration.md`.

**`configuration.md`**: `Precedence` first, then `| Option | Default | Purpose |` (for committed config files, say "Value in repository" when that is not a built-in default), environment variables, examples.

**`troubleshooting.md`**: one `##` per observable symptom ("The command did not change anything"), with cause and fix; an exit code or error table; a closing `Still blocked` section saying what to include in an issue.

**`contributing.md`**:

1. `Development setup`: clone, run, help and test commands, with what the first run creates.
2. `Tests and isolation`: what fixtures or mocks protect the developer's machine.
3. `Architecture`: `| Package | Responsibility |` table from the real source tree, then one sentence stating the direction of dependencies.
4. Where to make common changes, when the code shows a repeatable path.
5. `Continuous integration`: what the workflows actually run.
6. `Contributor reference`: links to the repository's CONTRIBUTING file and issues.

## Writing style

Short sentences, second person, task-first headings. Tables for options and comparisons, admonitions for warnings, fenced blocks tagged with their language (`text` for output). State defaults and destructive effects plainly. Link pages with relative `.md` links and repository files with absolute host URLs. Heading anchors keep accents (`usage.md#gérer-les-dates`).

## Diagrams

One hand-written SVG per workflow, starting from `templates/workflow.svg`:

* width 960, height fitted to the content, rounded light background;
* `role="img"`, `<title>` and a `<desc>` that tells the whole flow including branches;
* numbered heading with an accent bar in the light brand color (a different accent per diagram is fine);
* top-to-bottom cards and arrows, side-by-side cards for branches (split with `M480 440 V468 H254 V495` and `M480 468 H706 V495`, then merge back only when the flow continues); highlighted cards for defaults and safety gates; options in monospace;
* every box and branch matches code behavior; text stays inside its card (about 9px per character at 19px).
