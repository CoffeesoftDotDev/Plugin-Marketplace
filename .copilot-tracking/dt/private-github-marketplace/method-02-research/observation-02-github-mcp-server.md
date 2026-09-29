# Observation 02: github/github-mcp-server

Source observed: `https://github.com/github/github-mcp-server` on branch `main`, 2026-09-29.

## Raw observations

- The repository publishes an agent plugin under `agent-plugin/`.
- `agent-plugin/plugin.json` uses the Agent Plugins 1.0 schema and provides plugin metadata.
- `agent-plugin/mcp.json` uses the Agent Plugins MCP 1.0 schema.
- The MCP manifest root is `mcpServers`, not `servers`.
- The official remote declaration uses:
  - server name `github`
  - type `streamable-http`
  - URL `https://api.githubcopilot.com/mcp/`
- The Copilot CLI installation guide states that GitHub MCP is pre-installed with read-only tools enabled by default.
- `/mcp show github-mcp-server` verifies the built-in server.
- A custom remote configuration can pass an `Authorization` header, but the published agent plugin does not declare one.
- The guide's functional verification prompt is `List my GitHub repositories`.

## Researcher reflection

The official agent plugin is a strong format reference. It is a weak activation test for a Copilot CLI marketplace MVP because the same MCP server is already built into Copilot CLI; a successful GitHub tool call cannot by itself prove that marketplace installation activated the plugin.
