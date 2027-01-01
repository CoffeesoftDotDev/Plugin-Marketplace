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
/dev-docs-site mode=edit
/dev-docs-site mode=review
```

`edit` creates or updates the site in `docs/` (or `docs-site/` when `docs/` already holds anything else) and verifies it with a strict build. The navigation is a tree of sections, articles and sub-articles (installation, one section per module, security, infrastructure, contributing, decisions and so on), created only where the repository has real content. Every site, published or not, has English at its root and a complete French translation under `/fr/`, diagrams included. New sites put EN/FR flags next to the top-right page icons to open the same article in the other language. The generated Pages workflow stops a deployment only when English or French cannot be built; translation gaps, diagram differences and Sphinx warnings appear as warnings in the run.

`review` never changes files. It checks the build, links and anchors, then checks each page against the code at the reviewed revision. When the deployed revision is identifiable, it checks the published pages separately against that revision. It follows newcomer journeys, checks diagram accuracy and accessibility, and looks for needless duplication or better references such as a maintained OpenAPI spec or MADR-style decision record. It reports only recommendations that help readers, grouped by site navigation with source lines and evidence, and gives a reasoned score out of 20 when assessable, on the same contributor-oriented criteria that `edit` writes for. When the site is broken, it opens or reuses a corrective issue and assigns GitHub Copilot when permitted (`issue=none` to disable).

Optional inputs: `target=`, `source=`, `publish=pages|none`. Building requires Python 3.10+, preferably with [uv](https://docs.astral.sh/uv/).

Both modes honor the target repository's documentation rules and accepted deviations from the site model without overriding the skill's safeguards.

## README curator agent

In an interactive Copilot CLI session, use `/agent` and select **GH Readme Curator**. Ask it to audit or update documentation for a branch, release, or pull request.

The agent needs access to relevant GitHub tools to inspect commit and pull request history; tool availability depends on your environment. It reports evidence it cannot verify.

The agent is sourced from [Justrebl/entra-external-id-lab](https://github.com/Justrebl/entra-external-id-lab/blob/1701028527fc9455d177152aa264a22301feeb46/.github/agents/gh-readme-curator.agent.md).
