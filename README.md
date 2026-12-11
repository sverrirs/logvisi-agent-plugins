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
| `codex/logvisi/.codex-plugin/plugin.json`, `.mcp.json`, `skills/` | Codex, in its own plugin format |
| `*/assets/logo.png`, `logo-dark.png` | The Lögvísi mark, shown by Codex (`extensions.com.openai.interface` in `plugin.json`: logo, website, short description). Claude Code and the Agent Plugins format have no logo field |
| `.claude-plugin/marketplace.json` | Claude Code marketplace |
| `.github/plugin/marketplace.json` | Copilot CLI and VS Code marketplace |
| `.agents/plugins/marketplace.json` | Codex marketplace |
| `schemas/` | Copies of the published Agent Plugins 1.0 schemas, fetched 2026-12-11, used by the check |
| `scripts/check.py` | Checks that all of the above agree |

Why Codex has its own folder: Codex reads a plugin with a root `plugin.json` as an Agent Plugins
package and shows its model only the MCP tools that fit in 64,000 bytes of tool definitions. That
hid 25 of the 40 Lögvísi tools. A plugin in Codex's own format (`.codex-plugin/plugin.json`) has
no such limit, so the Codex folder must not contain a root `plugin.json`; the check fails if it does.

The server entry carries `type` and `url` and nothing else. Codex refuses an entry with any other
key ("unknown field `extensions`, expected `url` or `headers`") and then loads the skill without
the server, with no message. Codex reads the sign-in addresses from the server itself. The check
fails when an entry has another key.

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
`plugins/logvisi/.claude-plugin/plugin.json`, `codex/logvisi/.codex-plugin/plugin.json` and
`.github/plugin/marketplace.json` together; the check fails when they differ.

## What has been tested

- Claude Code 2.1.319: `claude plugin validate` passes for the plugin and the marketplace.
- The Agent Plugins files validate against the published schemas.
- Codex app 26.1201 (codex-cli 0.174): the plugin's server entry loads (`codex mcp list` shows `logvisi`); version 1.0.0 did not.
- Not tested: installing from GitHub in Claude Code, and installing in the Copilot CLI or in VS Code. Those files follow the
  vendors' documentation as read on 2026-12-11.

## License

Copyright (c) 2026 K65 ehf. All rights reserved.
