# Plugin-Marketplace

Private GitHub Copilot plugin marketplace for **CoffeesoftDotDev** members: MCP servers, skills, and plugins.

The [marketplace background](docs/marketplace-background.md) records the original decisions and research.

## Use the marketplace

Requires read access to this private repository (your `gh`/Copilot login must be a CoffeesoftDotDev member).

```shell
copilot plugin marketplace add CoffeesoftDotDev/Plugin-Marketplace
copilot plugin marketplace browse coffeesoft
copilot plugin install mslearn@coffeesoft
```

Inside an interactive session, the same commands are available as `/plugin ...`.

Update explicitly when you want a newer version:

```shell
copilot plugin marketplace update coffeesoft
copilot plugin update mslearn
```

## Available plugins

| Plugin | Type | Description |
|---|---|---|
| [mslearn](plugins/mslearn) | MCP (HTTP) | Microsoft Learn documentation search, fetch, and code samples |
| [documentation](plugins/documentation) | Agent + Skill | Reconcile READMEs with repository changes; generate and review developer documentation websites |
| [tech-presentations](plugins/tech-presentations) | Skill | Build, edit, clean, translate (EN/FR), audit, and bridge technical PowerPoint decks (PowerPoint Agent + python-pptx) |

## Publish a plugin

1. Create `plugins/<name>/` using the [Agent Plugins 1.0](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference#agent-plugins-10-manifest-fields) layout:
   - `plugin.json`: metadata with `$schema`, `name`, `version`
   - `mcp.json`: optional MCP servers under `mcpServers`
   - `skills/<skill>/SKILL.md`: optional skills
   - `com.github.copilot/agents/<agent>.agent.md`: optional Copilot CLI agents
2. Add an entry to [`.github/plugin/marketplace.json`](.github/plugin/marketplace.json) with the same `name` and `version`.
3. Open a pull request. The **Validate marketplace** workflow checks the manifests, and a code owner approves the merge.

Never commit secrets. Remote MCP headers are passed literally, so credentials must not live in `mcp.json`.
