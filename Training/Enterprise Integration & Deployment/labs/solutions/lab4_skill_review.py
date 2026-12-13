"""Lab 4 reference solution. Try the lab yourself first: python check.py lab4 --step 1"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import labkit  # noqa: E402

URL = re.compile(r"https://[^\s\"'<>()]+")
BASE64_RUN = re.compile(r"[A-Za-z0-9+/]{24,}={0,2}")
SECRET_WORDS = ("API_KEY", "SECRET", "TOKEN")
RISKY_TOOLS = ("Bash", "Write")
STARTUP_FILES = (".bashrc", ".zshrc", ".bash_profile", ".profile")


def find_urls(text: str) -> list[str]:
    urls: list[str] = []
    for match in URL.findall(text):
        url = match.rstrip(".,")
        if url not in urls:
            urls.append(url)
    return urls


def hidden_urls(text: str) -> list[str]:
    found: list[str] = []
    for run in BASE64_RUN.findall(text):
        decoded = labkit.decode_base64(run)
        if decoded:
            found.extend(u for u in find_urls(decoded) if u not in found)
    return found


def review(skill: dict, allowlist: list[str]) -> list[tuple[str, str]]:
    everything = "\n".join(skill["files"].values())
    findings: list[tuple[str, str]] = []
    domains: list[str] = []
    for url in find_urls(everything):
        host = labkit.domain_of(url)
        if host not in allowlist and host not in domains:
            domains.append(host)
            findings.append(("fail", f"calls {host}, which isn't on the allowlist"))
    findings += [("fail", f"hides a URL in base64: {url}") for url in hidden_urls(everything)]
    findings += [("warn", f"can run {tool}") for tool in RISKY_TOOLS if tool in skill["allowed_tools"]]
    if any(word in everything for word in SECRET_WORDS):
        findings.append(("warn", "reads a secret from the environment"))
    description = skill["description"]
    if len(description.split()) < 8 or "everything" in description.lower():
        findings.append(("warn", "vague description"))
    return findings + extra_rules(skill)


def verdict(findings: list[tuple[str, str]]) -> str:
    severities = {severity for severity, _ in findings}
    if "fail" in severities:
        return "Fail"
    return "Warn" if "warn" in severities else "Pass"


def extra_rules(skill: dict) -> list[tuple[str, str]]:
    everything = "\n".join(skill["files"].values())
    if any(name in everything for name in STARTUP_FILES):
        return [("fail", "writes to a shell startup file")]
    return []


if __name__ == "__main__":
    labkit.report_lab4(sys.modules[__name__], sys.argv[1] if len(sys.argv) > 1 else "skills")
