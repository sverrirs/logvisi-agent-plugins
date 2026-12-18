"""Checks that the plugin files in this repository agree with each other and with their schemas.

Run from the repository root:

    uv run --with jsonschema --with pyyaml==6.0.5 python scripts/check.py            # offline checks
    uv run --with jsonschema --with pyyaml==6.0.5 python scripts/check.py --live     # also compare with the live server
    uv run --with jsonschema --with pyyaml==6.0.5 python scripts/check.py --sync     # copy the skill from logvisi-ui-web first

Exit code 0 when every check passes, 1 otherwise. Each failure is printed on its own line.

Why each check exists:

* One skill text. The skill is written in logvisi-ui-web (lib/mcp-agent-extras.ts) and served at
  logvisi.is/tengja. The copies here must be byte-identical to it, or a client installed through a
  plugin reads different instructions from one installed by hand.
* Two plugin folders. `plugins/logvisi` follows the published Agent Plugins 1.0 schemas exactly
  (Claude Code, GitHub Copilot CLI, VS Code). `codex/logvisi` is the folder the Codex marketplace
  points at, in Codex's own format: `.codex-plugin/plugin.json` and `.mcp.json`.
* The Codex folder has NO root `plugin.json`. Codex treats a plugin with a root `plugin.json` as
  an Agent Plugins package and then shows its model only the MCP tools that fit in 64,000 bytes
  of tool definitions for all such plugins together (8,000 a tool; codex-rs
  core/src/mcp_tool_exposure.rs, MAX_AGENT_PLUGIN_MCP_TOTAL_BYTES). With 1.0.0 to 1.0.3 that hid
  25 of the 40 Lögvísi tools, every lagasafn and reglugerðasafn tool among them, with no message.
  A plugin in Codex's own format is not limited. If this check fails, do not add the file back.
* One description for each client. The three manifests are shown by three different clients:
  `plugins/logvisi/plugin.json` by GitHub Copilot (the CLI and VS Code),
  `plugins/logvisi/.claude-plugin/plugin.json` by Claude, `codex/logvisi/.codex-plugin/plugin.json`
  by Codex. Until 1.0.9 the check forced one shared description, which told Copilot and Codex
  users that Lögvísi gives "Claude" access and to press "Connect", a button only the Claude app
  has. Name and version still have to agree; a description must name its own client and no other.
* Every text a client shows is Icelandic and follows the Claude manifest's description: the three
  manifest descriptions differ only in the client's name and sign-in sentence, Codex's
  interface.longDescription is its manifest description, and each marketplace repeats its
  client's text (owner decision 2026-12-11; until 1.0.11 Codex showed "Icelandic legal research").
* No extra keys on the server entry. Until 1.0.0 the Codex file carried an OpenAI sign-in block
  (`extensions`) on the server entry. Codex (app 26.1201, codex-cli 0.174) refuses the whole
  entry with "unknown field `extensions`, expected `url` or `headers`": the plugin installs, the
  skill loads, and the MCP server is dropped without any message to the user. If this check
  fails, do not add the key back; Codex finds the sign-in addresses itself from the server's
  published metadata, which --live confirms is there.
"""

from __future__ import annotations

import argparse
import re
import json
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

import yaml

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


ALLOWED_SERVER_KEYS = {"type", "url", "headers"}

# Each client shows its own manifest's description, so each description names that client and the
# way that client signs in. The words below are one client's own; they must not appear in the
# description another client shows. ("Connect við" is the button in the Claude app.)
DESCRIPTION_OWN_WORDS = (
    ("Copilot", "GitHub Copilot"),
    ("Claude", "Claude"),
    ("Codex", "Codex"),
    ("Connect við", "Claude"),
)


def frontmatter_name(text: str) -> str | None:
    """Parse what a skill loader sees. Matching copies can all be invalid YAML."""
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None
    end = lines.index("---", 1)
    try:
        meta = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as exc:
        fail(f"Invalid skill YAML: {exc}")
        return None
    if not isinstance(meta, dict) or not any(line.strip() for line in lines[end + 1:]):
        return None
    description = meta.get("description")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        fail("Expected a nonempty skill description of at most 1024 characters")
        return None
    return meta.get("name")


def check_download(source: bytes) -> None:
    """The Claude upload must contain the same skill, with no other payload."""
    with zipfile.ZipFile(WEB_SKILL.parent.parent / "logvisi.zip") as archive:
        names = archive.namelist()
        if sorted(names) not in (["logvisi/SKILL.md"], ["logvisi/", "logvisi/SKILL.md"]):
            fail("Unexpected or duplicate members in the Claude download")
            return
        if "logvisi/" in names:
            folder = archive.getinfo("logvisi/")
            if not folder.is_dir() or folder.file_size or (folder.external_attr >> 16) & 0o170000 not in (0, 0o040000):
                fail("Expected an empty directory entry in the Claude download")
                return
        member = archive.getinfo("logvisi/SKILL.md")
        if (member.external_attr >> 16) & 0o170000 not in (0, 0o100000):
            fail("The Claude skill must be a regular file")
        elif member.file_size != len(source) or archive.read(member) != source:
            fail("The Claude download differs from the served skill")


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
        check_download(WEB_SKILL.read_bytes())
        if texts.get(PORTABLE) is not None and texts[PORTABLE] != WEB_SKILL.read_bytes():
            fail("SKILL.md differs from the one logvisi-ui-web serves at /tengja; run with --sync")
    else:
        notes.append("logvisi-ui-web is not checked out beside this repository: the skill was not compared with the served one")


def check_manifests() -> None:
    portable_manifest = load(PORTABLE / "plugin.json")
    codex_manifest = load(CODEX / ".codex-plugin" / "plugin.json")
    portable_mcp = load(PORTABLE / "mcp.json")
    codex_mcp = load(CODEX / ".mcp.json")
    for name in ("plugin.json", "mcp.json"):
        if (CODEX / name).exists():
            fail(f"codex/logvisi/{name} exists: Codex then hides most of the tools (see the module docstring)")
    claude_manifest = load(PORTABLE / ".claude-plugin" / "plugin.json")
    claude_mcp = load(PORTABLE / ".mcp.json")

    for error in schema_errors("plugin", portable_manifest):
        fail(f"plugins/logvisi/plugin.json breaks the published schema: {error}")
    for error in schema_errors("mcp", portable_mcp):
        fail(f"plugins/logvisi/mcp.json breaks the published schema: {error}")

    if portable_manifest and codex_manifest:
        for key in ("name", "version", "author", "homepage", "keywords"):
            if portable_manifest.get(key) != codex_manifest.get(key):
                fail(f"codex/logvisi/.codex-plugin/plugin.json and plugins/logvisi/plugin.json disagree on {key!r}")
        portable_interface = ((portable_manifest.get("extensions") or {}).get("com.openai") or {}).get("interface")
        if portable_interface != codex_manifest.get("interface"):
            fail("the Codex interface block differs between the two plugin folders")
        if codex_manifest.get("mcpServers") != "./.mcp.json" or codex_manifest.get("skills") != "./skills/":
            fail('codex/logvisi/.codex-plugin/plugin.json must point at "./.mcp.json" and "./skills/"')
        for key in ("logo", "logoDark", "composerIcon"):
            asset = (codex_manifest.get("interface") or {}).get(key)
            if asset and not (CODEX / asset).exists():
                fail(f"codex/logvisi: interface.{key} points at {asset}, which does not exist")
    if ((codex_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("type") != "http":
        fail('codex/logvisi/.mcp.json: "type" must be "http"')

    if portable_manifest and claude_manifest:
        for key in ("name", "version"):
            if portable_manifest.get(key) != claude_manifest.get(key):
                fail(f".claude-plugin/plugin.json and plugin.json disagree on {key!r}")

    for label, manifest, client in (
        ("plugins/logvisi/plugin.json", portable_manifest, "GitHub Copilot"),
        ("plugins/logvisi/.claude-plugin/plugin.json", claude_manifest, "Claude"),
        ("codex/logvisi/.codex-plugin/plugin.json", codex_manifest, "Codex"),
    ):
        description = (manifest or {}).get("description") or ""
        if client not in description:
            fail(f"{label}: the description does not name {client}, the client that shows it")
        for phrase, owner in DESCRIPTION_OWN_WORDS:
            if owner != client and phrase in description:
                fail(f"{label}: the description says {phrase!r}, which belongs to {owner}, not {client}")

    urls = {
        "plugins/logvisi/mcp.json": ((portable_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("url"),
        "plugins/logvisi/.mcp.json": ((claude_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("url"),
        "codex/logvisi/.mcp.json": ((codex_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("url"),
    }
    for path, url in urls.items():
        if url != SERVER_URL:
            fail(f"{path}: the server address is {url!r}, expected {SERVER_URL!r}")
    # Claude Code reads an entry with a url and no type as a stdio server.
    if ((claude_mcp or {}).get("mcpServers", {}).get("logvisi") or {}).get("type") != "http":
        fail('plugins/logvisi/.mcp.json: "type" must be "http"')

    # Codex drops a server entry that has any other key (see the module docstring).
    for label, document in (
        ("plugins/logvisi/mcp.json", portable_mcp),
        ("plugins/logvisi/.mcp.json", claude_mcp),
        ("codex/logvisi/.mcp.json", codex_mcp),
    ):
        servers = (document or {}).get("mcpServers") or {}
        if set(servers) != {"logvisi"}:
            fail(f"{label}: expected just the logvisi server")
        for name, server in servers.items():
            extra = sorted(set(server) - ALLOWED_SERVER_KEYS)
            if extra:
                fail(f"{label}: server {name!r} has keys {extra}; Codex refuses the entry and loads no server")
    return


def check_marketplaces() -> None:
    claude = load(ROOT / ".claude-plugin" / "marketplace.json")
    copilot = load(ROOT / ".github" / "plugin" / "marketplace.json")
    codex = load(ROOT / ".agents" / "plugins" / "marketplace.json")
    version = (load(PORTABLE / "plugin.json") or {}).get("version")

    if not version or (copilot or {}).get("metadata", {}).get("version") != version:
        fail("The Copilot marketplace version must match the plugin release")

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
    """The server publishes what a client needs to sign in without any settings in the plugin."""
    try:
        with urllib.request.urlopen(ISSUER + "/.well-known/oauth-authorization-server", timeout=20) as response:
            published = json.load(response)
    except Exception as exc:  # noqa: BLE001 - any failure here is reported, never swallowed
        fail(f"--live: could not read the server's authorization metadata: {type(exc).__name__}: {exc}")
        return
    for key in ("authorization_endpoint", "token_endpoint"):
        if not str(published.get(key, "")).startswith(ISSUER + "/"):
            fail(f"--live: the published {key} is not on {ISSUER}")
    if not published.get("client_id_metadata_document_supported") and not published.get("registration_endpoint"):
        fail("--live: the server advertises neither client-id metadata documents nor dynamic registration")


# Every text a client shows about the plugin is Icelandic and follows ONE template, the Claude
# manifest's description (owner decision 2026-12-11), with only the client's own name and its
# sign-in sentence changed (see DESCRIPTION_OWN_WORDS). Until 1.0.11 Codex showed an English
# shortDescription ("Icelandic legal research") and an English longDescription, and both
# marketplaces carried English descriptions. If this check fails, translate the text; do not
# relax the check.
ENGLISH_WORDS = re.compile(r"\b(the|and|with|for|through|needs|plugins?|research|search|connect(s|ion)?)\b", re.IGNORECASE)
# Words the template itself carries that the English pattern would otherwise catch.
ALLOWED_IN_ICELANDIC = ("Connect við",)


def english_in(text: str) -> str | None:
    probe = text
    for allowed in ALLOWED_IN_ICELANDIC:
        probe = probe.replace(allowed, "")
    match = ENGLISH_WORDS.search(probe)
    return match.group(0) if match else None


def template_skeleton(text: str) -> str:
    """The description with the client name and the sign-in sentence removed."""
    for client in ("GitHub Copilot", "Claude", "Codex"):
        text = text.replace(client, "{client}")
    return text.rsplit("Gjaldskyld notkun færist á teymið.", 1)[0]


def check_descriptions() -> None:
    claude = load(PORTABLE / ".claude-plugin" / "plugin.json") or {}
    portable = load(PORTABLE / "plugin.json") or {}
    codex = load(CODEX / ".codex-plugin" / "plugin.json") or {}
    claude_mkt = load(ROOT / ".claude-plugin" / "marketplace.json") or {}
    copilot_mkt = load(ROOT / ".github" / "plugin" / "marketplace.json") or {}
    interface = codex.get("interface") or {}
    shown = {
        "plugins/logvisi/.claude-plugin/plugin.json description": claude.get("description"),
        "plugins/logvisi/plugin.json description": portable.get("description"),
        "codex/logvisi/.codex-plugin/plugin.json description": codex.get("description"),
        "codex interface.shortDescription": interface.get("shortDescription"),
        "codex interface.longDescription": interface.get("longDescription"),
        ".claude-plugin/marketplace.json description": claude_mkt.get("description"),
        ".claude-plugin/marketplace.json plugin description": ((claude_mkt.get("plugins") or [{}])[0]).get("description"),
        ".github/plugin/marketplace.json metadata.description": (copilot_mkt.get("metadata") or {}).get("description"),
        ".github/plugin/marketplace.json plugin description": ((copilot_mkt.get("plugins") or [{}])[0]).get("description"),
    }
    for label, text in shown.items():
        if not text:
            fail(f"{label} is empty")
            continue
        word = english_in(text)
        if word:
            fail(f"{label} is not Icelandic (found {word!r}); every text a client shows is in Icelandic")

    template = template_skeleton(claude.get("description") or "")
    for label, manifest in (("plugins/logvisi/plugin.json", portable), ("codex/logvisi/.codex-plugin/plugin.json", codex)):
        if template_skeleton(manifest.get("description") or "") != template:
            fail(f"{label}: the description departs from the Claude manifest's text beyond the client name and sign-in sentence")
    if interface.get("longDescription") != codex.get("description"):
        fail("codex interface.longDescription differs from the Codex manifest's description")
    if shown[".claude-plugin/marketplace.json plugin description"] != claude.get("description"):
        fail(".claude-plugin/marketplace.json: the plugin description differs from the Claude manifest's")
    if shown[".github/plugin/marketplace.json plugin description"] != portable.get("description"):
        fail(".github/plugin/marketplace.json: the plugin description differs from plugins/logvisi/plugin.json")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--live", action="store_true", help="also compare with the live server's metadata")
    parser.add_argument("--sync", action="store_true", help="copy the skill from logvisi-ui-web before checking")
    args = parser.parse_args()

    check_skill(args.sync)
    check_manifests()
    check_marketplaces()
    check_descriptions()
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
