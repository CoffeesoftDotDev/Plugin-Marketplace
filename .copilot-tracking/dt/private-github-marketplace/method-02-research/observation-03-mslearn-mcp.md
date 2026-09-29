# Observation 03: Microsoft Learn MCP endpoint

Source observed: `https://learn.microsoft.com/api/mcp`, probed 2026-09-29 with an MCP `initialize` request.

## Raw observations

- HTTP 200, `Content-Type: text/event-stream`, `mcp-session-id` header returned: streamable HTTP transport.
- No authentication was required.
- `serverInfo`: `Microsoft Learn MCP Server` version `1.0.0`, protocol `2025-03-26`.
- Tools: `microsoft_docs_search`, `microsoft_code_sample_search`, `microsoft_docs_fetch`.
- Not listed as built into Copilot CLI (unlike GitHub MCP).

## Researcher reflection

Because it is not pre-installed and needs no credential, a successful `microsoft_docs_search` call after installing the plugin is attributable to the marketplace installation. The PAT requirement disappears from the pilot.
