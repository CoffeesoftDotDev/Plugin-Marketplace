# documentation

Provides the **GH Readme Curator** agent for reconciling repository READMEs and `docs/` Markdown with recent commits and pull requests.

## Install

After adding the marketplace, install the plugin:

```shell
copilot plugin install documentation@coffeesoft
```

In an interactive Copilot CLI session, use `/agent` and select **GH Readme Curator**. Ask it to audit or update documentation for a branch, release, or pull request.

The agent needs access to relevant GitHub tools to inspect commit and pull request history; tool availability depends on your environment. It reports evidence it cannot verify.

The agent is sourced from [Justrebl/entra-external-id-lab](https://github.com/Justrebl/entra-external-id-lab/blob/1701028527fc9455d177152aa264a22301feeb46/.github/agents/gh-readme-curator.agent.md).
