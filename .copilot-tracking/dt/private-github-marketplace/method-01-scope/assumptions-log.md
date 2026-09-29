# Assumptions log

| Status | Assumption |
|---|---|
| Known | The target organization is `CoffeesoftDotDev`. |
| Known | The MVP owner is an organization admin and will launch it alone. |
| Known | Discovery and installation through Copilot CLI are the first priority. |
| Known | The catalog repository must be private and restricted to organization members. |
| Known | Changes will be reviewed through pull requests by the central repository admin. |
| Known | The first asset references the Microsoft Learn MCP endpoint `https://learn.microsoft.com/api/mcp` (verified live, no auth). |
| Known | The MCP manifest root is `mcpServers` (official GitHub agent-plugin). |
| Known | No custom MCP implementation or hosting service is needed for the pilot. |
| Assumed | A plugin should be the unit that packages MCP configuration and future skills. |
| Assumed | GitHub's native marketplace contract can provide both repository-local and profile-level installation. |
| Assumed | Native marketplace mechanics can preserve a voluntarily updated, pinned version. |
| Assumed | Private repository access is sufficient to restrict catalog discovery and installation to organization members. |
| To validate | The current official GitHub Copilot marketplace specification and client support. |
| To validate | Whether Copilot CLI accepts `type: http` or requires `streamable-http` in a plugin `.mcp.json`. |
| To validate | The experience with at least one additional CoffeesoftDotDev member after the solo MVP. |
