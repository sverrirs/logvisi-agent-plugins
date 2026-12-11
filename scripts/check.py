"""Checks that the plugin files in this repository agree with each other and with their schemas.

Run from the repository root:

    uv run --with jsonschema python scripts/check.py            # offline checks
    uv run --with jsonschema python scripts/check.py --live     # also compare with the live server
    uv run --with jsonschema python scripts/check.py --sync     # copy the skill from logvisi-ui-web first

Exit code 0 when every check passes, 1 otherwise. Each failure is printed on its own line.

Why each check exists:

* One skill text. The skill is written in logvisi-ui-web (lib/mcp-agent-extras.ts) and served at
  logvisi.is/tengja. The copies here must be byte-identical to it, or a client installed through a
  plugin reads different instructions from one installed by hand.
* Two plugin folders. `plugins/logvisi` follows the published Agent Plugins 1.0 schemas exactly
  (Claude Code, GitHub Copilot CLI, VS Code). `codex/logvisi` is the same plugin plus the OpenAI
  sign-in block that OpenAI's plugin documentation asks for on the server entry and that the
  published schema does not allow. Apart from that block the two must be identical.
* The sign-in addresses in the Codex block must be the ones the server publishes (--live).
"""

from __future__ import annotations

import argparse
import copy
import json
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTABLE = ROOT / "plugins" / "logvisi"
CODEX = ROOT / "codex" / "logvisi"
SKILL = Path("skills") / "logvisi" / "SKILL.md"
WEB_SKILL = ROOT.parent / "logvisi-ui-web" / "public" / "tengja" / "logvisi" / "SKILL.md"
SERVER_URL = "https://mcp.logvisi.is/mcp"
ISSUER = "https://mcp.logvisi.is"

failures: list[str] = []
notes: list[str] = []


def fail(message: str) -> None:
    failures.append(message)


def load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"{path.relative_to(ROOT)} is missing")
    except json.JSONDecodeError as exc:
        fail(f"{path.relative_to(ROOT)} is not valid JSON: {exc}")
    return None


def schema_errors(schema_name: str, document) -> list[str]:
    from jsonschema import Draft202012Validator

    schema = load(ROOT / "schemas" / f"{schema_name}.schema.json")
    if schema is None or document is None:
        return []
    return [error.message[:200] for error in Draft202012Validator(schema).iter_errors(document)]


def without_openai_auth(mcp):
    """The Codex MCP file with the OpenAI extension removed from every server entry."""
    stripped = copy.deepcopy(mcp)
    for server in (stripped or {}).get("mcpServers", {}).values():
        server.pop("extensions", None)
    return stripped


def frontmatter_name(text: str) -> str | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip()
    return None


def check_skill(sync: bool) -> None:
    if sync:
        if not WEB_SKILL.exists():
            fail(f"--sync needs {WEB_SKILL}, which does not exist")
        else:
            for folder in (PORTABLE, CODEX):
                (folder / SKILL).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(WEB_SKILL, folder / SKILL)
    texts = {}
    for folder in (PORTABLE, CODEX):
        path = folder / SKILL
        if not path.exists():
            fail(f"{path.relative_to(ROOT)} is missing")
            continue
        texts[folder] = path.read_bytes()
        name = frontmatter_name(texts[folder].decode("utf-8"))
        if name != path.parent.name:
            fail(f"{path.relative_to(ROOT)}: frontmatter name {name!r} differs from its folder {path.parent.name!r}")
    if len(texts) == 2 and texts[PORTABLE] != texts[CODEX]:
        fail("the two SKILL.md copies differ; run with --sync")
    if WEB_SKILL.exists():
        if texts.get(PORTABLE) is not None and texts[PORTABLE] != WEB_SKILL.read_bytes():
            fail("SKILL.md differs from the one logvisi-ui-web serves at /tengja; run with --sync")
    else:
        notes.append("logvisi-ui-web is not checked out beside this repository: the skill was not compared with the served one")


def check_manifests() -> None:
    portable_manifest = load(PORTABLE / "plugin.json")
    codex_manifest = load(CODEX / "plugin.json")
    portable_mcp = load(PORTABLE / "mcp.json")
    codex_mcp = load(CODEX / "mcp.json")
    claude_manifest = load(PORTABLE / ".claude-plugin" / "plugin.json")
    claude_mcp = load(PORTABLE / ".mcp.json")

    for error in schema_errors("plugin", portable_manifest):
        fail(f"plugins/logvisi/plugin.json breaks the published schema: {error}")
    for error in schema_errors("mcp", portable_mcp):
        fail(f"plugins/logvisi/mcp.json breaks the published schema: {error}")
    for error in schema_errors("mcp", without_openai_auth(codex_mcp)):
        fail(f"codex/logvisi/mcp.json (sign-in block removed) breaks the published schema: {error}")

    if portable_manifest != codex_manifest:
        fail("codex/logvisi/plugin.json differs from plugins/logvisi/plugin.json")
    if without_openai_auth(codex_mcp) != portable_mcp:
        fail("codex/logvisi/mcp.json differs from plugins/logvisi/mcp.json in more than the sign-in block")

    if portable_manifest and claude_manifest:
        for key in ("name", "version", "description"):
            if portable_manifest.get(key) != claude_manifest.get(key):
                fail(f".claude-plugin/plugin.json and plugin.json disagree on {key!r}")

    urls = {
        "plugins/logvisi/mcp.json": ((portable_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("url"),
        "plugins/logvisi/.mcp.json": ((claude_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("url"),
        "codex/logvisi/mcp.json": ((codex_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("url"),
    }
    for path, url in urls.items():
        if url != SERVER_URL:
            fail(f"{path}: the server address is {url!r}, expected {SERVER_URL!r}")
    # Claude Code reads an entry with a url and no type as a stdio server.
    if ((claude_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("type") != "http":
        fail('plugins/logvisi/.mcp.json: "type" must be "http"')

    auth = (((codex_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("extensions", {}).get("com.openai") or {}).get("auth")
    if not auth:
        fail("codex/logvisi/mcp.json has no OpenAI sign-in block")
    else:
        for key in ("authorizationUrl", "tokenUrl"):
            if not str(auth.get(key, "")).startswith(ISSUER + "/"):
                fail(f"codex/logvisi/mcp.json: {key} is not on {ISSUER}")
    return


def check_marketplaces() -> None:
    claude = load(ROOT / ".claude-plugin" / "marketplace.json")
    copilot = load(ROOT / ".github" / "plugin" / "marketplace.json")
    codex = load(ROOT / ".agents" / "plugins" / "marketplace.json")
    version = (load(PORTABLE / "plugin.json") or {}).get("version")

    def entry(document, label):
        plugins = (document or {}).get("plugins") or []
        if len(plugins) != 1 or plugins[0].get("name") != "logvisi":
            fail(f"{label}: expected exactly one plugin named 'logvisi'")
            return None
        return plugins[0]

    for document, label, expected in (
        (claude, ".claude-plugin/marketplace.json", "./plugins/logvisi"),
        (copilot, ".github/plugin/marketplace.json", "./plugins/logvisi"),
    ):
        item = entry(document, label)
        if item is not None and item.get("source") != expected:
            fail(f"{label}: source is {item.get('source')!r}, expected {expected!r}")
    item = entry(copilot, ".github/plugin/marketplace.json")
    if item is not None and item.get("version") != version:
        fail(".github/plugin/marketplace.json: the plugin version differs from plugin.json")

    item = entry(codex, ".agents/plugins/marketplace.json")
    if item is not None:
        if item.get("source") != {"source": "local", "path": "./codex/logvisi"}:
            fail(".agents/plugins/marketplace.json: source must be the local path ./codex/logvisi")
        # OpenAI's documentation: always include policy.installation, policy.authentication and category.
        policy = item.get("policy") or {}
        if not policy.get("installation") or not policy.get("authentication") or not item.get("category"):
            fail(".agents/plugins/marketplace.json: policy.installation, policy.authentication and category are required")


def check_live() -> None:
    codex_mcp = load(CODEX / "mcp.json") or {}
    auth = ((codex_mcp.get("mcpServers", {}).get("logvisi") or {}).get("extensions", {}).get("com.openai") or {}).get("auth") or {}
    try:
        with urllib.request.urlopen(ISSUER + "/.well-known/oauth-authorization-server", timeout=20) as response:
            published = json.load(response)
    except Exception as exc:  # noqa: BLE001 - any failure here is reported, never swallowed
        fail(f"--live: could not read the server's authorization metadata: {type(exc).__name__}: {exc}")
        return
    if auth.get("authorizationUrl") != published.get("authorization_endpoint"):
        fail(f"--live: authorizationUrl differs from the published {published.get('authorization_endpoint')!r}")
    if auth.get("tokenUrl") != published.get("token_endpoint"):
        fail(f"--live: tokenUrl differs from the published {published.get('token_endpoint')!r}")
    missing = set(auth.get("baseScopes") or []) - set(published.get("scopes_supported") or [])
    if missing:
        fail(f"--live: the server does not publish these scopes: {sorted(missing)}")
    if (auth.get("client") or {}).get("mode") == "cimd" and not published.get("client_id_metadata_document_supported"):
        fail("--live: the server does not advertise client-id metadata documents, but client.mode is cimd")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--live", action="store_true", help="also compare with the live server's metadata")
    parser.add_argument("--sync", action="store_true", help="copy the skill from logvisi-ui-web before checking")
    args = parser.parse_args()

    check_skill(args.sync)
    check_manifests()
    check_marketplaces()
    if args.live:
        check_live()

    for note in notes:
        print(f"note: {note}")
    for message in failures:
        print(f"FAIL: {message}")
    print("all checks passed" if not failures else f"{len(failures)} check(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
