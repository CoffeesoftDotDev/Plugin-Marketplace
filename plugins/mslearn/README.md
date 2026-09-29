# mslearn

Adds the [Microsoft Learn MCP server](https://learn.microsoft.com/api/mcp) to GitHub Copilot. No authentication required.

## Tools

| Tool | Purpose |
|---|---|
| `microsoft_docs_search` | Search official Microsoft and Azure documentation |
| `microsoft_code_sample_search` | Find official code samples |
| `microsoft_docs_fetch` | Fetch a full documentation page as markdown |

## Install

```shell
copilot plugin install mslearn@coffeesoft
```

## Verify

In a Copilot CLI session, run `/mcp show mslearn`, then ask: *"Search Microsoft Learn for Azure Container Apps scaling"*.
