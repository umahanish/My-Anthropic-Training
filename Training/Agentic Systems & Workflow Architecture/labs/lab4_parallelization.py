"""Lab 4: parallelization. Sectioning (different jobs at once) and voting (same job, several times).

Sectioning: three focused reviewers read the same clause at the same time
    clause -> legal reviewer    \\
           -> finance reviewer   -> combine findings in code
           -> security reviewer /
Voting: ask the same yes/no question three times and take the majority
    clause -> vote 1, vote 2, vote 3 -> majority + agreement level -> low agreement goes to a person

Threads run the calls at the same time (plain threads also work inside Jupyter).

Run
    python lab4_parallelization.py --mock
    python lab4_parallelization.py
Try
    python lab4_parallelization.py --mock --serial   # one call at a time: compare the wall time
    python lab4_parallelization.py --mock --tricky   # an ambiguous clause: the votes split
"""
from __future__ import annotations

import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from agentlab import FAST, LabError, ask, banner, flag, json_of, make_client, run, user_texts

CLAUSE = ("This Agreement renews automatically for successive twelve (12) month terms unless either party gives "
          "written notice of non-renewal at least thirty (30) days before the end of the current term. Fees for a "
          "renewal term may increase by up to 9%. Customer data is deleted 15 days after termination.")
TRICKY = ("This Agreement may be extended for a further twelve (12) months by mutual agreement. Absent objection "
          "within thirty (30) days of the renewal notice, the extension is deemed accepted.")

REVIEWERS = {
    "legal": "You review renewal and notice terms only. Ignore pricing and data handling.",
    "finance": "You review prices, fees and increases only. Ignore legal notice and data handling.",
    "security": "You review data handling, retention and deletion only. Ignore pricing and notice terms.",
}
FINDING_SCHEMA = {
    "type": "object",
    "properties": {"finding": {"type": "string"}, "severity": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW"]}},
    "required": ["finding", "severity"],
    "additionalProperties": False,
}
VOTE_SCHEMA = {
    "type": "object",
    "properties": {"answer": {"type": "string", "enum": ["YES", "NO"]}, "quote": {"type": "string"}},
    "required": ["answer", "quote"],
    "additionalProperties": False,
}
VOTE_QUESTION = "If we do nothing at all, does this contract renew? Answer YES or NO and quote the words you relied on."


def review(client, role: str, clause: str) -> dict:
    response = ask(client, model=FAST, system=REVIEWERS[role], schema=FINDING_SCHEMA, label=f"review {role}",
                   messages=[{"role": "user", "content": f"Review this clause in one sentence.\n<clause>{clause}</clause>"}])
    return {"role": role, **json_of(response)}


def vote(client, clause: str, n: int) -> str:
    response = ask(client, model=FAST, schema=VOTE_SCHEMA, label=f"vote {n}",
                   messages=[{"role": "user", "content": f"{VOTE_QUESTION}\n<clause>{clause}</clause>\n(vote {n})"}])
    return json_of(response)["answer"]


def in_parallel(jobs: list, workers: int) -> tuple[list, float]:
    """Run zero-argument functions at the same time; return results in order and the wall time."""
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda job: job(), jobs))
    return results, time.perf_counter() - started


def main() -> None:
    banner("Lab 4: parallelization (sectioning and voting)")
    client = make_client(mock_script, latency=0.6)
    clause = TRICKY if flag("--tricky") else CLAUSE
    workers = 1 if flag("--serial") else 5
    print(f"Clause: {clause}\n")

    findings, wall = in_parallel([lambda r=r: review(client, r, clause) for r in REVIEWERS], workers)
    print("Sectioning: three focused reviewers")
    for f in findings:
        print(f"  {f['role']:8} {f['severity']:6} {f['finding']}")
    print(f"  wall time {wall:.2f}s with {workers} worker(s)\n")

    votes, wall = in_parallel([lambda n=n: vote(client, clause, n) for n in (1, 2, 3)], workers)
    answer, count = Counter(votes).most_common(1)[0]
    agreement = count / len(votes)
    print(f"Voting: {votes} -> majority {answer}, agreement {agreement:.0%} (wall time {wall:.2f}s)")
    if agreement < 1:
        print("  LOW AGREEMENT: the clause is ambiguous. Route it to a person instead of trusting the majority.")
    print(f"\nCHECKPOINT sectioning found {len(findings)} findings; voting majority {answer} at {agreement:.0%} agreement")
    if not flag("--tricky") and answer != "YES":
        raise LabError("The clause plainly auto-renews, so the majority should be YES. Check VOTE_QUESTION.")


# ------------------------------------------------------------------ offline stand-in for Claude
MOCK_FINDINGS = {
    "renewal and notice": ("Auto-renews for 12 months unless written notice arrives 30 days before the term ends.", "HIGH"),
    "prices, fees": ("A renewal can raise fees by up to 9% with no cap on later years.", "MEDIUM"),
    "data handling": ("Data is deleted 15 days after termination: plan an export before you cancel.", "MEDIUM"),
}


def mock_script(kw: dict):
    text = user_texts(kw)
    if "(vote" in text:
        split = "deemed accepted" in text and "(vote 2)" in text
        return json.dumps({"answer": "NO" if split else "YES", "quote": "renews automatically"})
    focus = next(k for k in MOCK_FINDINGS if k in kw.get("system", ""))
    finding, severity = MOCK_FINDINGS[focus]
    return json.dumps({"finding": finding, "severity": severity})


if __name__ == "__main__":
    run(main)
