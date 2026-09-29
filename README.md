# Plugin-Marketplace

Private GitHub Copilot plugin marketplace for **CoffeesoftDotDev** members: MCP servers, skills, and plugins.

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

## Publish a plugin

1. Create `plugins/<name>/` using the [Agent Plugins 1.0](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference#agent-plugins-10-manifest-fields) layout:
   - `plugin.json`: metadata with `$schema`, `name`, `version`
   - `mcp.json`: optional MCP servers under `mcpServers`
   - `skills/<skill>/SKILL.md`: optional skills
2. Add an entry to [`.github/plugin/marketplace.json`](.github/plugin/marketplace.json) with the same `name` and `version`.
3. Open a pull request. The **Validate marketplace** workflow checks the manifests, and a code owner approves the merge.

Never commit secrets. Remote MCP headers are passed literally, so credentials must not live in `mcp.json`.
