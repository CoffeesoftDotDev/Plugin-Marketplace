# Marketplace background and decisions

This record consolidates the marketplace's initial scope and research from September 29, 2026. It is historical context, not a statement that every observation or assumption remains current.

## Goal and stakeholders

The original goal was a private, centralized marketplace in `CoffeesoftDotDev` where authenticated organization members could discover and install approved MCP servers, skills, and plugins using native GitHub Copilot marketplace features.

For the initial MVP, the repository administrator acted as the publisher, reviewer, approver, and consumer. Organization members were expected to become consumers and potentially contributors later. Plugin maintainers and organization security or GitHub policy owners were identified as future stakeholders; the latter had not yet been identified individually.

## MVP decisions

- Use a private organization repository and the native Copilot plugin marketplace contract, with plugins as the packaging and versioning unit.
- Target Copilot CLI first. Use repository-local installation as the intended default, while leaving profile-level installation selectable.
- Start with a Microsoft Learn MCP plugin using `https://learn.microsoft.com/api/mcp`; no custom MCP service or hosting is needed.
- Prefer explicit, voluntary updates rather than automatically moving installations to the latest version.
- Review contributions and changes through pull requests approved by the central repository administrator.
- Use a successful `microsoft_docs_search` call after installation as the intended pilot activation check.

VS Code Copilot Chat and GitHub App consumption, multiple contributors or approval tiers, broader quality and security automation, and authenticated MCP servers were deferred. The MVP was subsequently built in [#1](https://github.com/CoffeesoftDotDev/Plugin-Marketplace/pull/1); the historical notes recorded that real-world use by additional members was still pending.

## Evidence observed

### GitHub Copilot plugins

On September 29, 2026, the team inspected [github/copilot-plugins](https://github.com/github/copilot-plugins) on `main`. The observed catalog entry point was `.github/plugin/marketplace.json`, with `name`, `metadata`, `owner`, and `plugins` at the top level. Entries used a name, description, and source, with optional metadata; sources included relative plugin directories and GitHub repository objects. An observed local plugin included `plugin.json`, skills, hooks, scripts, and a README.

The marketplace README described MCP servers as coming soon, but its WorkIQ entry pointed to the [WorkIQ plugin](https://github.com/microsoft/work-iq). The observed plugin had a root `.mcp.json` with an HTTP endpoint and OAuth configuration under `mcpServers`, GitHub-specific metadata under `.github/plugin/plugin.json`, equivalent Claude and Codex metadata, and skills. Its documentation used `/plugin install workiq@work-iq`. This established a hosted HTTP example, not evidence for local `npx` execution, environment-variable injection, private access, installation scope, or version pinning.

### GitHub MCP server

On September 29, 2026, the team inspected the [GitHub MCP server](https://github.com/github/github-mcp-server) on `main`. Its `agent-plugin/` used Agent Plugins 1.0 manifests; the MCP manifest used `mcpServers` and declared the `github` server as `streamable-http` at `https://api.githubcopilot.com/mcp/`. The published agent plugin did not declare an authorization header, although custom remote configurations could provide one.

The then-current Copilot CLI guide described GitHub MCP as pre-installed with read-only tools enabled, suggested `/mcp show github-mcp-server` to inspect it, and used "List my GitHub repositories" as a functional check. Because the server was already built in, a successful GitHub tool call alone could not prove that installing a marketplace plugin activated it.

### Microsoft Learn MCP server

An MCP `initialize` request to [Microsoft Learn MCP](https://learn.microsoft.com/api/mcp) on September 29, 2026 returned HTTP 200, an event-stream content type, and an MCP session ID without authentication. The observed server identified itself as Microsoft Learn MCP Server version `1.0.0`, using protocol `2025-03-26`, and exposed `microsoft_docs_search`, `microsoft_code_sample_search`, and `microsoft_docs_fetch`.

The notes did not identify this server as built into Copilot CLI. It was therefore selected over GitHub MCP for a pilot whose successful search could be attributed to marketplace installation. The probe established endpoint behavior; it did not itself demonstrate a successful marketplace installation or search.

## Assumptions and outstanding validation

The original notes treated private repository access as a possible way to restrict discovery and installation, and assumed native marketplace mechanics could support repository-local and profile-level installation and voluntary version updates. Those assumptions were not established by the recorded observations.

The research plan called for checking current marketplace and plugin contracts, private access, installation scope, version and update behavior, authentication, and a locally observable installation-to-activation journey. It also proposed a usability observation with another organization member after the solo MVP. The historical notes left the following questions open:

- Whether the native contract supports the desired scope and version-pinning behavior.
- Whether a plugin MCP declaration accepts `type: http` or requires `streamable-http`.
- Which automated checks should be mandatory before approval.
- How installation and authentication work for at least one additional organization member.

These are historical research gaps, not claims about current platform support.
