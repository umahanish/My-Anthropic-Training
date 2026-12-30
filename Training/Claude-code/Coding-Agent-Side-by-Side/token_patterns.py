"""Which secret patterns catch which tokens? The token-guardrail exercise of Lesson 7.9b.

    python token_patterns.py                    # compare the blog's pattern with the course pattern
    python token_patterns.py --fake fine-grained  # print one FAKE token to paste in Lab Step 4

The LangChain blog guards its coding agent with
    PIIMiddleware("github_token", detector=r"ghp_[A-Za-z0-9]{36}", strategy="block")
That only matches CLASSIC personal access tokens. The fine-grained tokens GitHub now
recommends start with github_pat_ and slip straight through.

Every sample below is built at run time from a prefix and filler letters, so no file in
this course holds anything that looks like a real token (and secret scanners stay quiet).
The fakes are not valid tokens: they are the right shape and nothing more.
"""
from __future__ import annotations

import argparse
import re
import sys

# The blog's detector, exactly as published.
BLOG_PATTERN = r"ghp_[A-Za-z0-9]{36}"

# The course pattern. Same text in solution/.claude/hooks/token_guard.py (run_all_checks.py
# proves the two match). Shape-based: prefix plus a long run of token characters.
COURSE_PATTERN = (
    r"\b(?:"
    r"gh[pousr]_[A-Za-z0-9]{36,}"        # classic PAT (ghp_), OAuth (gho_), app user (ghu_), app server (ghs_), refresh (ghr_)
    r"|github_pat_[A-Za-z0-9_]{40,}"     # fine-grained personal access token
    r"|sk-ant-[A-Za-z0-9_-]{20,}"        # Anthropic API key or a claude setup-token token
    r")"
)

FILL = "FAKE0EXAMPLE0NOT0A0REAL0TOKEN0"


def _body(length: int) -> str:
    return (FILL * 4)[:length]


def fake(kind: str) -> str:
    """Return a made-up string with the shape of a token of this kind."""
    if kind == "classic":
        return "gh" + "p_" + _body(36)
    if kind == "fine-grained":
        return "github" + "_pat_" + _body(22) + "_" + _body(59)
    if kind == "oauth":
        return "gh" + "o_" + _body(36)
    if kind == "app-server":
        return "gh" + "s_" + _body(36)
    if kind == "anthropic":
        return "sk-" + "ant-" + "api03-" + _body(40)
    raise ValueError(f"unknown kind: {kind}")


KINDS = ["classic", "fine-grained", "oauth", "app-server", "anthropic"]

# Text that must NOT be blocked: people talk about tokens without pasting one.
SAFE = [
    "Create a fine-grained token (it starts with github_pat_) and keep it in gh's login.",
    "The blog's regex is ghp_ followed by 36 letters or digits.",
    "Set CLAUDE_CODE_OAUTH_TOKEN as a repository secret.",
    "git push -u origin fix/allowance-boundary",
]


def matches(pattern: str, text: str) -> bool:
    return re.search(pattern, text) is not None


def table() -> list[tuple[str, bool, bool]]:
    return [(kind, matches(BLOG_PATTERN, fake(kind)), matches(COURSE_PATTERN, fake(kind))) for kind in KINDS]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fake", choices=KINDS, help="print one fake token of this kind and stop")
    args = parser.parse_args()
    if args.fake:
        print(fake(args.fake))
        return 0

    print(f"{'Token kind':14} {'Blog pattern':14} {'Course pattern':14}")
    for kind, blog, course in table():
        print(f"{kind:14} {'caught' if blog else 'MISSED':14} {'caught' if course else 'MISSED':14}")
    false_alarms = [text for text in SAFE if matches(COURSE_PATTERN, text)]
    print(f"\nFalse alarms on {len(SAFE)} ordinary sentences: {len(false_alarms)}")
    return 1 if false_alarms or not all(course for _, _, course in table()) else 0


if __name__ == "__main__":
    sys.exit(main())
