# Research plan

## Objectives

1. Establish the current native marketplace catalog contract.
2. Establish the native Copilot plugin contract for the official GitHub Copilot HTTP MCP endpoint.
3. Verify private-repository access, installation scopes, and update/version behavior.
4. Verify how the official endpoint authenticates from Copilot CLI and which observable call proves activation.

## Sources and methods

| Priority | Source | Method | Evidence sought |
|---|---|---|---|
| 1 | `github/copilot-plugins` | Repository observation | Real catalog location, schema, source forms, and local plugin layout |
| 2 | Official GitHub documentation | Documentation review | Supported MCP declaration, commands, scopes, private access, and version behavior |
| 3 | Local CoffeesoftDotDev prototype | Workflow observation | Actual add, discover, install, run, and update behavior |
| 4 | Second organization member | Short usability observation after MVP | Authentication and installation outside the admin account |

## Current gap

The official GitHub agent plugin establishes the manifest format, but GitHub MCP is already built into Copilot CLI. The remaining research decision is whether the MVP should test only marketplace installation or choose a non-built-in component whose activation is attributable to that installation.
