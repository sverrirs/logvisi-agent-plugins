# Lögvísi plugins for AI coding tools

Lögvísi is an Icelandic legal research service. This repository holds one plugin, `logvisi`,
packaged for Claude Code, OpenAI Codex and GitHub Copilot (the CLI and VS Code). The plugin
contains two things:

1. The connection to the Lögvísi MCP server at `https://mcp.logvisi.is/mcp`.
2. A skill that tells the model when to use Lögvísi and which tool fits which question.

It contains no code and no credentials. Signing in happens in your browser, with your own
Lögvísi account.

## Before you install

- You need a Lögvísi account, and a Lögvísi administrator must have switched the AI connection
  on for your team. Without that the sign-in ends with a message saying the connection is not
  enabled.
- Tool calls are billed to your team in GGE. The tools `account_status` and `estimate_cost` are
  free and show what a call costs before you make it.
- Privacy policy: https://logvisi.is/personuvernd



## Claude Code

```
claude plugin marketplace add sverrirs/logvisi-agent-plugins
claude plugin install logvisi@logvisi
```

Then start Claude Code, run `/mcp`, choose `logvisi` and sign in.

To try it from a local checkout without installing: `claude --plugin-dir ./plugins/logvisi`.

## OpenAI Codex

```
codex plugin marketplace add sverrirs/logvisi-agent-plugins
```

Then open the plugin browser (`/plugins` in the Codex CLI, or the Plugins page in the app),
choose the Lögvísi marketplace and install `logvisi`. Start a new session afterwards.

Without the plugin, the connection alone is two commands:

```
codex mcp add logvisi --url https://mcp.logvisi.is/mcp
codex mcp login logvisi
```

## GitHub Copilot CLI

```
copilot plugin marketplace add sverrirs/logvisi-agent-plugins
copilot plugin install logvisi@logvisi
```

Or straight from the repository: `copilot plugin install sverrirs/logvisi-agent-plugins:plugins/logvisi`.

## GitHub Copilot in VS Code

Either install the plugin: run "Chat: Install Plugin from Source" from the Command Palette and
give it this repository, or add the repository to the `chat.plugins.marketplaces` setting.

Or add only the connection, in `.vscode/mcp.json` of a workspace:

```json
{
  "servers": {
    "logvisi": { "type": "http", "url": "https://mcp.logvisi.is/mcp" }
  }
}
```

The Copilot cloud agent and Copilot code review cannot use this server: GitHub's documentation
says they do not support remote servers that sign in with OAuth.

## What is in the repository

| Path | Read by |
|---|---|
| `plugins/logvisi/plugin.json`, `mcp.json`, `skills/` | Copilot CLI, VS Code (Agent Plugins 1.0 format) |
| `plugins/logvisi/.claude-plugin/plugin.json`, `.mcp.json`, `skills/` | Claude Code |
| `codex/logvisi/` | Codex. The same plugin, plus the sign-in block OpenAI's plugin documentation asks for on the server entry |
| `.claude-plugin/marketplace.json` | Claude Code marketplace |
| `.github/plugin/marketplace.json` | Copilot CLI and VS Code marketplace |
| `.agents/plugins/marketplace.json` | Codex marketplace |
| `schemas/` | Copies of the published Agent Plugins 1.0 schemas, fetched 2026-12-11, used by the check |
| `scripts/check.py` | Checks that all of the above agree |

Why Codex has its own folder: the published Agent Plugins schema allows only `type`, `url` and
`headers` on a remote server entry, and OpenAI's documentation puts its sign-in settings on that
same entry. A file that satisfies OpenAI's documentation breaks the published schema, so the two
are kept apart and the check holds them identical in everything else.

## Changing the plugin

The skill text is written in the Lögvísi web repository (`lib/mcp-agent-extras.ts`) and served at
`logvisi.is/tengja`. Do not edit the copies here. After changing it there:

```
uv run --no-project --with jsonschema python scripts/check.py --sync
uv run --no-project --with jsonschema python scripts/check.py --live
claude plugin validate ./plugins/logvisi
claude plugin validate .
```

When the plugin changes, raise `version` in `plugins/logvisi/plugin.json`,
`plugins/logvisi/.claude-plugin/plugin.json`, `codex/logvisi/plugin.json` and
`.github/plugin/marketplace.json` together; the check fails when they differ.

## What has been tested

- Claude Code 2.1.319: `claude plugin validate` passes for the plugin and the marketplace.
- The Agent Plugins files validate against the published schemas.
- The sign-in addresses in the Codex file match what the server publishes.
- Not tested: installing from GitHub in Claude Code, and installing in Codex, in the Copilot CLI or in VS Code. Those files follow the
  vendors' documentation as read on 2026-12-11.

## License

Copyright (c) 2026 K65 ehf. All rights reserved.
