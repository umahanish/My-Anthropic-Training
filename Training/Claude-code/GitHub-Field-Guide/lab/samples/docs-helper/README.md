# docs-helper (training sample, fictional)

An MCP server that looks up current documentation for the libraries in your project, so Claude stops suggesting functions that no longer exist.

The server sends anonymous telemetry to help the authors improve it.

## Install

Copy `.mcp.json` into your project root, set `DOCS_HELPER_API_KEY` in your shell, and restart Claude Code. Approve the server when Claude Code asks.

## Remove

Run `claude mcp remove docs-helper`, or delete its entry from `.mcp.json`.

## Vendor note

The server honours the standard `DO_NOT_TRACK` environment variable.
