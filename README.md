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

Installing does not sign you in. Sign in once, in one of three ways:

- In the Claude desktop app: open the Lögvísi plugin page and press Connect beside `logvisi`.
- In Claude Code: run `/mcp`, choose `plugin:logvisi:logvisi` and sign in.
- In a terminal: `claude mcp login plugin:logvisi:logvisi` (not yet tried with a plugin server).

Until then Claude Code shows the server as "Needs authentication" and gives the model none of its
tools; the skill tells the model to ask you to sign in when that happens.

To get a new version, refresh the marketplace first, then update:

```
claude plugin marketplace update logvisi
claude plugin update logvisi@logvisi
```

Removing and adding the plugin again without the refresh installs the old version, because the
plugin is read from the local copy of the marketplace. Restart Claude afterwards.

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

Install the CLI first if you do not have it (`npm install -g @github/copilot`, or
`winget install GitHub.Copilot`), then:

```
copilot plugin marketplace add sverrirs/logvisi-agent-plugins
copilot plugin install logvisi@logvisi
```

Or straight from the repository: `copilot plugin install sverrirs/logvisi-agent-plugins:plugins/logvisi`.

`copilot plugin list` should then show `logvisi@logvisi`, and `copilot mcp list` should show
`logvisi (http)` under "Plugin servers".

Your GitHub account needs a Copilot plan that allows the CLI and third-party MCP servers. Without
one, Copilot answers "Third-party MCP servers are disabled by your organization's Copilot policy"
and "Access denied by policy settings", and never contacts Lögvísi. The settings are at
https://github.com/settings/copilot (for an organization account, its administrator sets them).

To get a new version:

```
copilot plugin marketplace update logvisi
copilot plugin update logvisi
```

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

## Descriptions

Every text a client shows about the plugin is in Icelandic and uses one template, the
`description` in `plugins/logvisi/.claude-plugin/plugin.json`. The Copilot and Codex manifests
change only the client's name and the sign-in sentence. Codex's `interface.longDescription` is the
Codex description, `interface.shortDescription` is "Íslensk lög, reglugerðir, dómar og úrskurðir",
and each marketplace file repeats its client's text. `scripts/check.py` fails on English text or
on a description that leaves the template.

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
uv run --no-project --with jsonschema --with pyyaml==6.0.5 python scripts/check.py --sync
uv run --no-project --with jsonschema --with pyyaml==6.0.5 python scripts/check.py --live
claude plugin validate ./plugins/logvisi
claude plugin validate .
```

When the plugin changes, raise `version` in `plugins/logvisi/plugin.json`,
`plugins/logvisi/.claude-plugin/plugin.json`, `codex/logvisi/.codex-plugin/plugin.json` and
`.github/plugin/marketplace.json` together; the check fails when they differ.

Each of the three manifests carries its own `description`, because each is shown by a different
client: it names that client and how that client signs in. The check fails when a description
names another client.

## Release 1.0.14

Ask for a comparison of two to four selected decisions. The client can use
`appeals_compare` or `court_compare` to see which recorded facts differ,
which agree and which are missing. Check the original wording before quoting.
Research answers should name the collection, period or edition and any gaps.
A cost estimate can use item counts before the decisions have been identified.

On Windows, Codex can discover the skill but fail to read it when the shell
reports that the app runtime provisioning service is unavailable. If your
Codex build lists `host_skills_read` in `codex features list`, the experimental
native reader can load the instructions without a working shell. Enable it
with `codex features enable host_skills_read` and open a new conversation.
This setting applies to all skills. To reverse it use
`codex features disable host_skills_read`. The gateway also sends core guidance
to clients at connection time. A successful tool call alone does not prove
that the local skill was read.

## Release 1.0.13

This release fixes a skill header that strict YAML readers rejected. The validator now
loads both skill files and compares them with the website and Claude download when
the web checkout is present. Update the plugin or replace the manually uploaded skill.
For ChatGPT projects and Copilot agents, copy the revised instructions from
[the setup page](https://logvisi.is/tengja). Previously pasted text stays unchanged.

The shared skill covers case comparisons, citation chains, legislative history,
quotation checks and spending limits. Preserve complete links when citing decisions.
Use the [research scenarios](research-evaluation.md) to compare answers across clients.

## Research guidance in 1.0.12

The skill asks the client to pass the decision period and court or board, verify the original
passages, and distinguish the full comparison group from its nearest examples. The public
example is at [logvisi.is/gervigreind](https://logvisi.is/gervigreind). The team pays for
metered calls. Opening a result in the Lögvísi website can add a separate lookup charge.

## What has been tested

- Claude Code 2.1.319: `claude plugin validate` passes for the plugin and the marketplace.
- Claude desktop app 18.57950 with Claude Code 2.1.337, 2026-12-11, versions 1.0.5 to 1.0.9: installed
  from this marketplace on GitHub. The plugin page shows the manifest's display name, description
  and version, the connector with a Connect button, and the skill. Sign-in and tool calls from
  Claude Code were not finished in that run.
- The Agent Plugins files validate against the published schemas.
- Codex app 26.1201 (codex-cli 0.174), 2026-12-11, version 1.0.4: installed from this marketplace, sign-in on install completed (Codex identified itself with a client-id metadata document), and a chat listed all 40 tools and the skill. Tool calls from Codex were not tested in that run.
- Copilot CLI 1.0.124 on Windows, 2026-12-11, version 1.0.9: the two install commands above work,
  `copilot plugin list` shows `logvisi@logvisi (v1.0.9)` with one skill, and `copilot mcp get logvisi`
  shows type `http`, the server address and "Source plugin: logvisi". So the CLI accepts
  `"type": "streamable-http"` in `mcp.json`. Sign-in and tool calls were not reached: the GitHub
  account used had no Copilot access.
- Not tested: installing in VS Code. Those steps follow the vendor's documentation as read on
  2026-12-11.

## What the Claude app shows, and what it does not

Seen on 2026-12-11 on the plugin page of the Claude desktop app:

- The description is shown as plain text. Line breaks are kept; HTML tags and markdown are shown
  as written. Write it as short paragraphs and lines that start with a bullet character.
- A plugin from a marketplace of your own shows "Unknown developer" and a generic icon, although
  the manifest names an author and an icon. The plugins that show a developer and a logo are
  listed in Anthropic's directory. How the app decides is not documented.
- The plugin format has no field for example prompts or categories; they are in the description.

## Known issues with Codex

Both were found on 2026-12-11 with the Codex app 26.1201 (codex-cli 0.174.0-alpha.17) and are
fixed in 1.0.4. They are written down because neither gives the user an error, and both come
back if the Codex folder is "tidied" to match the other one. `scripts/check.py` fails on either.

### 1. A root `plugin.json` hides most of the tools (1.0.0 to 1.0.3)

- What the user saw: the plugin installed, sign-in worked, and Codex reported 15 Lögvísi tools:
  11 appeals tools, 3 court tools and `account_status`. No lagasafn or reglugerðasafn tool. Asked
  what an article of a law says, Codex answered from althingi.is.
- Cause: Codex reads a plugin whose manifest is a root `plugin.json` as an Agent Plugins package.
  For those it shows its model only the MCP tools whose definitions fit in 64,000 bytes for all
  such plugins together, and no single tool above 8,000 bytes
  (`MAX_AGENT_PLUGIN_MCP_TOTAL_BYTES` and `MAX_AGENT_PLUGIN_MCP_SPEC_BYTES` in
  `codex-rs/core/src/mcp_tool_exposure.rs`). A tool that does not fit is hidden and nothing is
  logged. The 40 Lögvísi tool definitions are well above 64,000 bytes.
- What decides the format: `codex-rs/core-plugins/src/manifest.rs`. A root `plugin.json` is the
  Agent Plugins format; `.codex-plugin/plugin.json` is Codex's own format, which has no limit.
- Fix: `codex/logvisi/` carries `.codex-plugin/plugin.json` (with `"mcpServers": "./.mcp.json"`,
  `"skills": "./skills/"` and a top-level `interface` block) and `.mcp.json`, and no root
  `plugin.json`.
- How to see it again: in a Codex chat ask which Lögvísi tools it has. Fewer than 40 means the
  limit is back. Codex's server list still says 40 (`tool_count=40` in `~/.codex/logs_2.sqlite`),
  so count what the model reports, not what the server list shows.
- The limits are constants in Codex's source and may change in a later Codex version.

### 2. An extra key on the server entry drops the server (1.0.0)

- What the user saw: the plugin page listed the skill and no MCP server, Codex never contacted
  the server and never asked to sign in, and it tried to open logvisi.is in its own browser.
- Cause: the server entry carried an `extensions` block with OpenAI sign-in settings, taken from
  OpenAI's plugin documentation. Codex refused the entry: "unknown field `extensions`, expected
  `url` or `headers`" (a WARN from `codex_core_plugins::loader` in `~/.codex/logs_2.sqlite`).
- Fix: the entry is `type` and `url` only. Codex finds the sign-in addresses from the server's
  published metadata.

### Smaller things worth knowing

- Codex shows at most three default prompts and drops the rest.
- Codex reads the website from `interface.websiteURL`, not from `homepage`.
- After a push, the Codex app keeps its old copy of the marketplace. Refresh it with
  `codex plugin marketplace upgrade logvisi`. On Windows the app does not put `codex` on PATH;
  the program is `codex.exe` in the app's `resources` folder.
- The page "Authentication complete. You may close this window." after sign-in is served by
  Codex on the user's own machine and cannot be changed from here.
- To see how Codex reads a plugin without installing it: add this checkout as a marketplace in a
  throwaway `CODEX_HOME` (`codex plugin marketplace add <path>`), then `codex mcp list` and the
  app server's `plugin/read` request.

## License

Copyright (c) 2026 K65 ehf. All rights reserved.
