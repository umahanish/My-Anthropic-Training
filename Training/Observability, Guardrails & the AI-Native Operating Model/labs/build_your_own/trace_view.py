"""Draw traces from traces.jsonl as a waterfall, in the terminal or as an SVG picture.

    python trace_view.py                 # the last interaction
    python trace_view.py --list          # one line per interaction
    python trace_view.py --pick 3        # the third interaction in --list
    python trace_view.py --svg trace.svg # also save the waterfall as a picture
"""
from __future__ import annotations

import argparse
import json
from html import escape
from pathlib import Path

BAR = 40
COLOURS = {"interaction": "#534AB7", "llm": "#0F6E56", "tool": "#BA7517", "error": "#C0392B"}


def load(path: Path) -> dict[str, list[dict]]:
    traces: dict[str, list[dict]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():  # NOSONAR: local CLI, the person running it chooses the file
        if line.strip():
            span = json.loads(line)
            traces.setdefault(span["trace_id"], []).append(span)
    return traces


def ordered(spans: list[dict]) -> list[tuple[int, dict]]:
    """Depth-first order, children sorted by start time, so the tree reads top to bottom."""
    kids: dict[str | None, list[dict]] = {}
    for s in spans:
        kids.setdefault(s["parent_id"], []).append(s)
    out: list[tuple[int, dict]] = []

    def walk(parent: str | None, depth: int) -> None:
        for s in sorted(kids.get(parent, []), key=lambda x: x["start"]):
            out.append((depth, s))
            walk(s["span_id"], depth + 1)

    walk(None, 0)
    return out


def label(span: dict) -> str:
    a = span["attributes"]
    bits = [span["name"]]
    for key in ("gen_ai.tool.name", "decision", "allowed", "reason", "outcome", "cost_usd", "error"):
        if key in a and a[key] not in ("", None):
            bits.append(f"{key.split('.')[-1]}={a[key]}")
    return " ".join(str(b) for b in bits)


def colour(span: dict) -> str:
    if span["status"] == "error" or span["attributes"].get("allowed") is False:
        return COLOURS["error"]
    return COLOURS.get(span["name"], "#5F5E5A")


def text_waterfall(rows: list[tuple[int, dict]]) -> str:
    t0 = rows[0][1]["start"]
    total = max(rows[0][1]["duration_ms"], 0.001)
    lines = []
    for depth, s in rows:
        offset = int((s["start"] - t0) * 1000 / total * BAR)
        width = max(1, int(s["duration_ms"] / total * BAR))
        bar = " " * min(offset, BAR - 1) + ("!" if s["status"] == "error" else "#") * width
        lines.append(f"{bar:<{BAR + 1}} {s['duration_ms']:>8.1f} ms  {'  ' * depth}{label(s)}")
    return "\n".join(lines)


def svg_waterfall(rows: list[tuple[int, dict]]) -> str:
    t0 = rows[0][1]["start"]
    total = max(rows[0][1]["duration_ms"], 0.001)
    left, width, row_h = 360, 420, 26
    height = 40 + row_h * len(rows)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{left + width + 90}" height="{height}" '
             f'font-family="sans-serif" font-size="12">',
             f'<text x="10" y="20" font-weight="bold">Trace {rows[0][1]["trace_id"][:8]}: '
             f'{total:.0f} ms</text>']
    for i, (depth, s) in enumerate(rows):
        y = 34 + i * row_h
        x = left + (s["start"] - t0) * 1000 / total * width
        w = max(2.0, s["duration_ms"] / total * width)
        parts.append(f'<text x="{10 + depth * 14}" y="{y + 14}">{escape(label(s)[:52])}</text>')
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="18" rx="3" fill="{colour(s)}"/>')
        parts.append(f'<text x="{left + width + 8}" y="{y + 14}">{s["duration_ms"]:.0f} ms</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default="traces.jsonl")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--pick", type=int, help="interaction number from --list (1 = first)")
    ap.add_argument("--svg", help="save the waterfall to this SVG file")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.exists():
        raise SystemExit(f"{path} not found. Run python run_agent.py first (and finish STEP 1).")
    traces = list(load(path).values())
    traces.sort(key=lambda spans: min(s["start"] for s in spans))
    if args.list:
        for n, spans in enumerate(traces, 1):
            root = ordered(spans)[0][1]
            print(f"{n:>2}. {root['duration_ms']:>7.1f} ms  {len(spans):>2} spans  "
                  f"{root['attributes'].get('outcome', '?')}")
        return
    rows = ordered(traces[(args.pick or len(traces)) - 1])
    print(text_waterfall(rows))
    if args.svg:
        Path(args.svg).write_text(svg_waterfall(rows), encoding="utf-8")  # NOSONAR: local CLI, the person running it chooses the file
        print(f"\nSaved {args.svg}. Open it in a browser.")


if __name__ == "__main__":
    main()
