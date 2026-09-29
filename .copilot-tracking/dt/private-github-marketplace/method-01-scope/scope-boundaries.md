# Scope boundaries

## Initial request

Create a private GitHub marketplace in CoffeesoftDotDev for MCP servers, skills, and plugins.

## Discovered priority

Provide one private, centralized entry point where an authenticated organization member can discover and install an approved asset through native GitHub Copilot marketplace mechanics.

## MVP in scope

- Private repository in `CoffeesoftDotDev`.
- Native GitHub Copilot plugin marketplace/catalog contract.
- Copilot CLI as the first consuming surface.
- Plugins as the publishing and versioning unit.
- One pilot plugin referencing the Microsoft Learn MCP endpoint at `https://learn.microsoft.com/api/mcp` (not built into Copilot CLI, no authentication).
- Local repository installation as the default; profile-level installation remains selectable.
- Explicit, voluntary updates rather than automatic movement to the latest version.
- The pilot proves activation by a successful `microsoft_docs_search` call after marketplace installation.
- Contributions and changes enter through pull requests approved by the central repository admin.

## Deferred

- VS Code Copilot Chat consumption.
- GitHub App consumption.
- Multiple contributors, reviewers, or approval tiers.
- Broad quality and security automation beyond what the first native catalog requires.
- A custom MCP implementation or hosting service.

## Open questions

- Exact current GitHub schema and paths for a private Copilot plugin marketplace.
- Exact native commands and behavior for repository-local versus profile installation.
- Whether the native contract supports all desired version-pinning behavior.
- Authenticated MCP servers (PAT / OAuth) are deferred to a later plugin.
- Whether Copilot CLI accepts `type: http` or requires `streamable-http` in a plugin `.mcp.json`.
- Which automated checks should become mandatory before approval.
