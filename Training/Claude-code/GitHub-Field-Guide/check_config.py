"""Check the safe project set-up from Lab Step 4 of the GitHub field guide.

    python check_config.py --init ~/field-guide-lab     (makes the starter project)
    python check_config.py --path ~/field-guide-lab     (checks your work)

The starter files are copied straight from the three READMEs, the way most people
install MCP servers. Your job is to make them safe. This script only reads the two
JSON files: it starts no server, needs no Node.js and makes no network calls.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SERVERS = ("context7", "github", "playwright")
PINNED = re.compile(r"^((?:@[\w.-]+/)?[\w.-]+)@(\d+\.\d+\.\d+[\w.-]*)$")
SECRET_KEY = re.compile(r"(token|secret|password|api[_-]?key|authorization)", re.I)
SECRET_FLAGS = ("--api-key", "--token", "--secret")
EXAMPLES = {"context7": "@upstash/context7-mcp@4.9.20", "playwright": "@playwright/mcp@0.0.88"}

STARTER_MCP = {
    "mcpServers": {
        "context7": {
            "command": "npx",
            "args": ["-y", "@upstash/context7-mcp@latest", "--api-key", "paste-your-key-here"],
        },
        "github": {
            "type": "http",
            "url": "https://api.githubcopilot.com/mcp/",
            "headers": {"Authorization": "Bearer paste-your-token-here"},
        },
        "playwright": {"command": "npx", "args": ["@playwright/mcp@latest"]},
    }
}
STARTER_SETTINGS = {"permissions": {"allow": ["Bash(*)"]}}


def load(path: Path) -> tuple[dict | None, str]:
    if not path.exists():
        return None, f"{path.name} not found at {path}"
    try:
        return json.loads(path.read_text(encoding="utf-8")), ""
    except ValueError as err:
        return None, f"{path.name} is not valid JSON: {err}"


def npx_args(server: dict) -> list[str] | None:
    """The arguments after 'npx', or None if the server doesn't start with npx."""
    command = server.get("command", "")
    args = list(server.get("args", []))
    if command.lower() in ("cmd", "cmd.exe") and args[:1] in (["/c"], ["/C"]):
        command, args = (args[1] if len(args) > 1 else ""), args[2:]
    if Path(command).name.lower() not in ("npx", "npx.cmd"):
        return None
    return args


def literal_secrets(node: object, path: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}" if path else key
            if isinstance(value, str) and SECRET_KEY.search(key) and "${" not in value:
                found.append(here)
            found += literal_secrets(value, here)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            if isinstance(value, str) and i > 0 and node[i - 1] in SECRET_FLAGS and "${" not in value:
                found.append(f"{path}[{i}]")
            found += literal_secrets(value, f"{path}[{i}]")
    return found


def check(project: Path) -> list[tuple[bool, str]]:
    results: list[tuple[bool, str]] = []

    def expect(ok: bool, good: str, bad: str) -> None:
        results.append((ok, good if ok else bad))

    mcp, err = load(project / ".mcp.json")
    if mcp is None:
        return [(False, err)]
    servers = mcp.get("mcpServers", {})
    for name in SERVERS:
        expect(name in servers, f"{name}: present in .mcp.json",
               f"{name}: missing from .mcp.json (keep the three servers: {', '.join(SERVERS)})")
    if not all(name in servers for name in SERVERS):
        return results

    for name in ("context7", "playwright"):
        args = npx_args(servers[name])
        if args is None:
            results.append((False, f"{name}: should start with npx (or 'cmd /c npx' on Windows)"))
            continue
        packages = [a for a in args if not a.startswith("-") and "@" in a and "${" not in a]
        package = packages[0] if packages else ""
        expect(bool(PINNED.match(package)), f"{name}: version pinned ({package})",
               f"{name}: pin an exact version, like {EXAMPLES[name]}, not '{package or 'no version'}'")

    expect("--isolated" in servers["playwright"].get("args", []), "playwright: --isolated (no browser profile saved)",
           "playwright: add --isolated so the browser keeps no profile, cookies or logins on disk")

    github = servers["github"]
    url = str(github.get("url", "")).rstrip("/")
    expect(github.get("type") == "http" and url.endswith("/readonly"), "github: remote server in read-only mode",
           "github: use type http and the read-only URL (end it with /readonly)")
    auth = str(github.get("headers", {}).get("Authorization", ""))
    expect(auth.startswith("Bearer ${") and auth.endswith("}"), "github: token read from ${GITHUB_PAT}",
           'github: set the header to "Bearer ${GITHUB_PAT}" and keep the token in your environment')

    secrets = literal_secrets(mcp)
    expect(not secrets, "no secret written into .mcp.json",
           "secrets written into .mcp.json (use ${VAR} instead): " + ", ".join(secrets))

    settings, err = load(project / ".claude" / "settings.json")
    if settings is None:
        results.append((False, err))
        return results
    perms = settings.get("permissions", {})
    allow, deny = perms.get("allow", []), perms.get("deny", [])
    broad = [r for r in allow if r in ("Bash", "Bash(*)", "*", "Write", "Edit")]
    expect(not broad, "settings: no blanket allow rules", f"settings: remove blanket allow rules {broad}")
    expect(perms.get("defaultMode") != "bypassPermissions", "settings: permission prompts stay on",
           "settings: don't set defaultMode to bypassPermissions")
    expect(any(".env" in r for r in deny), "settings: .env files denied",
           'settings: add a deny rule for secrets files, like "Read(./.env)"')
    expect(any(r.startswith("mcp__") for r in deny), "settings: at least one MCP tool denied",
           'settings: deny one MCP tool you never want used, like "mcp__playwright__browser_file_upload"')
    return results


def init(project: Path) -> int:
    if (project / ".mcp.json").exists():
        print(f"{project / '.mcp.json'} already exists; nothing changed.")
        return 1
    (project / ".claude").mkdir(parents=True, exist_ok=True)
    (project / ".mcp.json").write_text(json.dumps(STARTER_MCP, indent=2) + "\n", encoding="utf-8")
    (project / ".claude" / "settings.json").write_text(json.dumps(STARTER_SETTINGS, indent=2) + "\n", encoding="utf-8")
    print(f"Starter project made in {project}. Now run: python check_config.py --path {project}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--init", type=Path, metavar="FOLDER", help="make the starter project")
    group.add_argument("--path", type=Path, metavar="FOLDER", help="check your project")
    args = parser.parse_args(argv)
    if args.init:
        return init(args.init.expanduser())
    results = check(args.path.expanduser())
    for ok, msg in results:
        print(f"{'PASS' if ok else 'FAIL'}  {msg}")
    passed = all(ok for ok, _ in results)
    print("\nAll checks pass: a safe, reviewable set-up." if passed else "\nFix the FAIL lines and run again.")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
