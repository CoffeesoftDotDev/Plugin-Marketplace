# documentation

Provides:

* the **GH Readme Curator** agent for reconciling repository READMEs and `docs/` Markdown with recent commits and pull requests;
* the **dev-docs-site** skill for generating and reviewing a developer documentation website, separate from the repository's Markdown documentation.

## Install

After adding the marketplace, install the plugin:

```shell
copilot plugin install documentation@coffeesoft
```

## Documentation website skill

The site uses Sphinx, Furo and MyST on the model of the [Archivist documentation](https://coffeesoftdotdev.github.io/archivist/). Run it in the repository to document:

```text
/dev-docs-site mode=edit lang=fr
/dev-docs-site mode=review
```

`edit` creates or updates the site in `docs/` (or `docs-site/` when `docs/` already holds anything else) and verifies it with a strict build. `review` never changes files: it checks the site against the model and the code, then checks the links and anchors of the built site. When the site is broken, it opens or reuses an issue assigned to GitHub Copilot if your rights allow it (`issue=none` to disable). Optional inputs: `target=`, `source=`, `publish=pages|none`. Building requires Python 3.10+, preferably with [uv](https://docs.astral.sh/uv/).

## README curator agent

In an interactive Copilot CLI session, use `/agent` and select **GH Readme Curator**. Ask it to audit or update documentation for a branch, release, or pull request.

The agent needs access to relevant GitHub tools to inspect commit and pull request history; tool availability depends on your environment. It reports evidence it cannot verify.

The agent is sourced from [Justrebl/entra-external-id-lab](https://github.com/Justrebl/entra-external-id-lab/blob/1701028527fc9455d177152aa264a22301feeb46/.github/agents/gh-readme-curator.agent.md).
