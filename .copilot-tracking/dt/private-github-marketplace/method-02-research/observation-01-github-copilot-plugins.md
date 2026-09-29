# Observation 01: github/copilot-plugins

Source observed: `https://github.com/github/copilot-plugins` on branch `main`, 2026-09-29.

## Raw observations

- The marketplace entry point is `.github/plugin/marketplace.json`.
- Top-level marketplace fields observed: `name`, `metadata`, `owner`, and `plugins`.
- Each plugin entry includes `name`, `description`, and `source`; many also include `version`, author, repository, license, homepage, and keywords.
- A local plugin source can be a relative path such as `./plugins/build-perf-cpp`.
- An external source can be an object with `source: github`, `repo`, and an optional `path`.
- The observed local plugin contains `plugin.json`, `skills/`, `hooks/`, scripts, and a README.
- Its `plugin.json` declares metadata plus component paths such as `skills` and `hooks`.
- The marketplace repository README describes MCP servers as `coming soon`, but its `workiq` entry references an external plugin at `microsoft/work-iq/plugins/workiq`.
- Following that source reveals `.mcp.json` at the plugin root.
- WorkIQ's `.mcp.json` declares an HTTP MCP server under `mcpServers`, with URL and OAuth configuration.
- WorkIQ's GitHub-specific metadata lives at `.github/plugin/plugin.json`.
- Equivalent metadata also appears under `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`.
- WorkIQ includes `skills/` alongside its MCP declaration.
- WorkIQ documentation gives the native installation command `/plugin install workiq@work-iq`.
- WorkIQ explicitly connects to a hosted MCP endpoint; it does not launch a local process.

## Researcher reflection

This is direct evidence for the catalog, plugin metadata, skill packaging, and hosted HTTP MCP declaration. It is not yet evidence for a local `npx` MCP declaration, environment-variable injection, private-marketplace behavior, installation scope, or version-pinning semantics.
