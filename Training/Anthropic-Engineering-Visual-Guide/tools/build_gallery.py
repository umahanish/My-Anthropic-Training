"""Draws the one-page gallery of all 22 Anthropic engineering articles as a single SVG poster.

    python tools/build_gallery.py            # writes gallery/engineering-gallery.svg
    python tools/build_gallery.py --check    # exits 1 if the committed SVG is out of date

Every tile is drawn here from simple boxes, arrows and words, so the poster is our own work. It only
summarises each article in a line and points to the original on anthropic.com. Standard library only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "gallery" / "engineering-gallery.svg"

TILE_W, TILE_H, GAP, MARGIN = 360, 340, 24, 40
COLS = 4
HEADER_H, BAND_H, FOOTER_H = 150, 46, 70
WIDTH = MARGIN * 2 + COLS * TILE_W + (COLS - 1) * GAP

INK, MUTED, PAPER = "#1f2937", "#4b5563", "#fffdf7"
STATUS = {"Taught": ("#15803d", "#dcfce7"), "Partly": ("#b45309", "#fef3c7"), "New": ("#1d4ed8", "#dbeafe")}

CHAPTERS = [
    ("1", "Agent patterns", "How an agent is put together", "#c2410c", "#fff7ed"),
    ("2", "Tools", "What the agent can reach, and how cheaply", "#1d4ed8", "#eff6ff"),
    ("3", "Harnesses", "Keeping long work on track and measured", "#7c3aed", "#f5f3ff"),
    ("4", "Safety", "Limits that hold even when the model is wrong", "#b91c1c", "#fef2f2"),
    ("5", "At scale", "What happens with thousands of agents", "#15803d", "#f0fdf4"),
    ("6", "Memory and teams", "Added December 2026: remembering, and working as an organisation", "#0f766e", "#f0fdfa"),
]

# number, short title, what it shows, why students need it, status, module, card file (or None)
TILES = [
    ("01", "Building effective agents", "Fixed workflows first; a free agent loop only when the path is unknown.",
     "Stops students from building an agent where three prompts in a row would do.", "Taught", "8", None),
    ("02", "Multi-agent research", "A lead agent plans and hands searches to parallel subagents.",
     "Shows when the extra tokens of a team pay off, and when they do not.", "Partly", "8", "02-multi-agent-research"),
    ("03", "Context engineering", "Everything shares one attention budget; keep only high-signal tokens.",
     "Explains why long agents get worse, and what to cut, compact or move out.", "Partly", "4", "03-context-engineering"),
    ("04", "Contextual retrieval", "Add a line of context to each chunk, then search two ways and rerank.",
     "A cheap fix that makes RAG find the right chunk much more often.", "Taught", "5", None),
    ("05", "Writing tools for agents", "Design a tool for how an agent reads it, then improve it with evals.",
     "Most agent failures start at a vague tool, not at the model.", "Partly", "6", "05-writing-agent-tools"),
    ("06", "Advanced tool use", "Search for tools, call them from code, and teach them by example.",
     "What to do when one agent has fifty tools instead of five.", "New", "6", "06-advanced-tool-use"),
    ("07", "Code execution with MCP", "Servers become code files; the agent writes a script and gets one answer.",
     "Keeps big data out of the context window and cuts tokens sharply.", "New", "6", "07-code-execution-with-mcp"),
    ("08", "Agent Skills", "Load a skill in three steps: name, instructions, then files only if needed.",
     "Lets one agent hold many skills without filling its context.", "Taught", "7", None),
    ("09", "Long-running harnesses", "Each session works like a new shift: read notes, do one thing, commit.",
     "How an agent keeps going for days without losing the thread.", "New", "8", "09-long-running-agents"),
    ("10", "App harness design", "A planner, a builder and a separate skeptical judge of the running app.",
     "Agents grade their own work too kindly; a second agent fixes that.", "New", "8", "10-app-harness-design"),
    ("11", "Managed agents", "Brain, hands and session log as separate parts that fail on their own.",
     "The shape of a hosted agent that can run overnight with no one watching.", "Taught", "8", None),
    ("12", "Evals for agents", "Many tries per task, several kinds of grader, pass@k and pass^k.",
     "Without evals, every prompt change is a guess.", "Taught", "10", None),
    ("13", "Sandboxing Claude Code", "Two walls around the agent: one for files, one for the network.",
     "Fewer approval prompts and more safety at the same time.", "Taught", "10", None),
    ("14", "Auto mode", "Safe actions pass by rule; the rest go to a fast filter, then a careful check.",
     "A real design for letting an agent act without asking about everything.", "Partly", "10", "14-claude-code-auto-mode"),
    ("15", "Containing Claude", "Hard limits in the environment first; approvals and classifiers on top.",
     "Checks that rely on odds will miss something; walls do not.", "New", "10", "15-containing-claude"),
    ("16", "Confidential inference", "Prompts stay encrypted except inside one small, attested loader.",
     "Answers the client question: who can see our prompts?", "New", "9", "16-confidential-inference"),
    ("17", "Infrastructure noise", "Same model, different container sizes, different scores.",
     "Teaches students to read benchmark gaps with care.", "New", "10", "17-infrastructure-noise"),
    ("18", "Parallel Claudes build a compiler", "Sixteen agents, no boss, one shared repo and lock files.",
     "Shows that tests, not a manager, steer agents at scale.", "New", "7", "18-parallel-claudes-c-compiler"),
    ("19", "Messages API to Rust", "Replay live traffic through old and new code and compare fingerprints.",
     "Writing the code was quick; proving it behaves the same was the job.", "New", "9", "19-messages-api-to-rust"),
    ("20", "Redesigning source control", "Thin clients, regional caches and a server that does the heavy work.",
     "What thousands of agent merges a day do to your platform.", "New", "9", "20-redesigning-source-control"),
    ("21", "Agent memory and dreaming", "Memory in layers, and an offline pass that checks notes against the log.",
     "A wrong note is trusted forever unless something checks it.", "New", "8", "21-agent-memory-and-dreaming"),
    ("22", "Scaling agents at Anthropic", "Tens of thousands of agents in teams, with identity, sandboxes and checks.",
     "Real evidence of what breaks when every engineer runs ten agents.", "New", "9", "22-scaling-agents-at-anthropic"),
]


# ---------- drawing helpers (coordinates are inside a 320 x 132 sketch area) ----------

def box(x, y, w, h, label="", fill="#ffffff", stroke=INK, size=11, dash=False, bold=False, r=6):
    d = ' stroke-dasharray="4 3"' if dash else ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" '
           f'stroke-width="1.6"{d}/>']
    lines = label.split("|") if label else []
    for i, line in enumerate(lines):
        ty = y + h / 2 + (i - (len(lines) - 1) / 2) * (size + 2) + size * 0.35
        weight = ' font-weight="700"' if bold else ""
        out.append(f'<text x="{x + w / 2}" y="{ty:.1f}" font-size="{size}" text-anchor="middle" '
                   f'fill="{INK}"{weight}>{escape(line)}</text>')
    return "".join(out)


def arrow(x1, y1, x2, y2, color=INK, dash=False, both=False):
    d = ' stroke-dasharray="4 3"' if dash else ""
    start = ' marker-start="url(#head-start)"' if both else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.6"{d}'
            f' marker-end="url(#head)"{start}/>')


def path(d, color=INK, dash=False, end=True):
    da = ' stroke-dasharray="4 3"' if dash else ""
    m = ' marker-end="url(#head)"' if end else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.6"{da}{m}/>'


def text(x, y, s, size=10, color=MUTED, anchor="middle", bold=False, italic=False):
    extra = (' font-weight="700"' if bold else "") + (' font-style="italic"' if italic else "")
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}"{extra}>{escape(s)}</text>'


def circle(cx, cy, r, label="", fill="#ffffff", size=10, stroke=INK):
    out = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
    if label:
        out += text(cx, cy + size * 0.35, label, size, INK)
    return out


def cylinder(x, y, w, h, label, fill="#ffffff"):
    ry = 6
    return (f'<path d="M{x},{y + ry} a{w / 2},{ry} 0 0,0 {w},0 a{w / 2},{ry} 0 0,0 {-w},0 v{h - 2 * ry} '
            f'a{w / 2},{ry} 0 0,0 {w},0 v{-(h - 2 * ry)}" fill="{fill}" stroke="{INK}" stroke-width="1.6"/>'
            + text(x + w / 2, y + h / 2 + 7, label, 10, INK))


def cross(x, y, s=7, color="#b91c1c"):
    return (f'<line x1="{x - s}" y1="{y - s}" x2="{x + s}" y2="{y + s}" stroke="{color}" stroke-width="2.2"/>'
            f'<line x1="{x - s}" y1="{y + s}" x2="{x + s}" y2="{y - s}" stroke="{color}" stroke-width="2.2"/>')


def tick(x, y, color="#15803d"):
    return f'<path d="M{x - 6},{y} l4,5 l9,-10" fill="none" stroke="{color}" stroke-width="2.4"/>'


# ---------- one sketch per article (tint = the chapter's light colour, accent = its strong colour) ----------

def sketch(n, tint, accent):
    s = []
    if n == "01":
        s += [text(70, 12, "Workflow: path is known", 10, accent, bold=True)]
        s += [box(8, 24, 38, 26, "1", tint), arrow(46, 37, 56, 37), box(56, 24, 38, 26, "2", tint),
              arrow(94, 37, 104, 37), box(104, 24, 38, 26, "3", tint)]
        s += [box(8, 66, 134, 26, "route, parallel, review", "#ffffff", size=9, dash=True)]
        s += [text(70, 112, "start here", 10, MUTED, italic=True)]
        s += [f'<line x1="160" y1="6" x2="160" y2="124" stroke="#d1d5db" stroke-width="1.2"/>']
        s += [text(244, 12, "Agent: path is unknown", 10, accent, bold=True)]
        s += [box(200, 30, 88, 30, "LLM", tint, bold=True), box(176, 88, 60, 26, "Tools"), box(252, 88, 60, 26, "Results")]
        s += [arrow(222, 60, 210, 88), arrow(252, 101, 238, 101), arrow(280, 88, 268, 60)]
        s += [text(244, 128, "loop until done", 10, MUTED, italic=True)]
    elif n == "02":
        s += [box(110, 4, 100, 28, "Lead agent", tint, bold=True)]
        for i, x in enumerate((14, 118, 222)):
            s += [box(x, 58, 84, 26, f"Subagent {i + 1}"), arrow(160, 32, x + 42, 58)]
            s += [path(f"M{x + 42},84 Q{x + 42},{106 if i != 1 else 92} {136 + i * 24},100", accent, dash=True)]
        s += [box(112, 100, 96, 26, "Report + cites", "#ffffff", size=10)]
        s += [text(36, 46, "plan", 9, MUTED, italic=True), text(290, 46, "search", 9, MUTED, italic=True)]
    elif n == "03":
        s += [box(60, 2, 200, 126, "", "#ffffff", r=8), text(160, 16, "one context window", 10, accent, bold=True)]
        rows = [("System prompt", True), ("Tool definitions", True), ("Old tool output", False),
                ("Useful history", True), ("Unused examples", False)]
        for i, (label, keep) in enumerate(rows):
            y = 24 + i * 20
            s += [box(72, y, 150, 16, label, tint if keep else "#f3f4f6", size=9, dash=not keep, r=3)]
            s += [tick(240, y + 9) if keep else cross(240, y + 8, 5)]
        s += [text(296, 60, "keep", 10, "#15803d", bold=True), text(296, 104, "cut", 10, "#b91c1c", bold=True)]
    elif n == "04":
        s += [box(4, 10, 62, 30, "Chunk"), arrow(66, 25, 80, 25), box(80, 10, 82, 30, "+ context|line", tint, size=10)]
        s += [arrow(162, 25, 182, 14), arrow(162, 25, 182, 50)]
        s += [box(182, 2, 64, 24, "Embed", size=10), box(182, 40, 64, 24, "BM25", size=10)]
        s += [arrow(246, 14, 262, 34), arrow(246, 52, 262, 38), box(262, 22, 54, 30, "Rerank", tint, size=10)]
        s += [arrow(289, 52, 289, 82), box(230, 82, 86, 28, "Best chunks", "#ffffff", size=10)]
        s += [text(110, 74, "the chunk now says", 9, MUTED, italic=True),
              text(110, 88, "which doc it came from", 9, MUTED, italic=True)]
    elif n == "05":
        pts = [(118, 4, "Prototype tool"), (214, 52, "Run evals"), (118, 100, "Read transcripts"), (14, 52, "Agent edits")]
        for x, y, label in pts:
            s += [box(x, y, 92, 28, label, tint if label == "Run evals" else "#ffffff", size=10)]
        s += [path("M210,18 Q258,18 258,50"), path("M258,80 Q258,114 212,114"),
              path("M118,114 Q60,114 60,82"), path("M60,52 Q60,18 116,18")]
        s += [text(164, 70, "repeat", 11, accent, bold=True)]
    elif n == "06":
        for i, (title, sub) in enumerate((("Tool search", "load only|what is needed"), ("Call from code", "skip the|middle steps"),
                                         ("Use examples", "show a|correct call"))):
            x = 4 + i * 106
            s += [box(x, 4, 100, 28, title, tint, size=10, bold=True), box(x, 40, 100, 44, sub, "#ffffff", size=9)]
        for k in range(8):
            s += [f'<rect x="{10 + k * 11}" y="98" width="8" height="10" fill="#e5e7eb" stroke="{MUTED}"/>']
        s += [f'<rect x="43" y="98" width="8" height="10" fill="{accent}"/>', text(54, 124, "50 tools, load 1", 9, MUTED)]
        s += [box(122, 94, 88, 22, "for t in ...:", "#ffffff", size=9), text(166, 128, "code runs the loop", 9, MUTED)]
        s += [box(228, 94, 88, 22, '{"id": 42}', "#ffffff", size=9), text(272, 128, "fewer bad calls", 9, MUTED)]
    elif n == "07":
        s += [box(4, 40, 70, 34, "Agent", tint, bold=True), arrow(74, 50, 118, 50), text(96, 44, "script", 9, MUTED)]
        s += [box(118, 4, 198, 122, "", "#ffffff", dash=True, r=8), text(217, 18, "sandbox", 10, accent, bold=True)]
        s += [box(130, 26, 84, 22, "servers/", tint, size=10), box(142, 54, 84, 20, "drive.ts", size=9),
              box(142, 78, 84, 20, "crm.ts", size=9)]
        s += [box(238, 36, 68, 52, "big data|stays here", "#f3f4f6", size=9)]
        s += [arrow(226, 64, 238, 64)]
        s += [arrow(118, 80, 74, 80, accent), text(96, 98, "one line", 9, accent, bold=True)]
    elif n == "08":
        widths = [(100, "1. Name + one line", "always loaded", tint), (150, "2. SKILL.md", "when relevant", "#ffffff"),
                  (200, "3. Scripts and files", "only if needed", "#f3f4f6")]
        for i, (w, label, note, fill) in enumerate(widths):
            y = 6 + i * 42
            s += [box(120 - w / 2, y, w, 30, label, fill, size=10, bold=i == 0)]
            s += [text(120 + w / 2 + 8, y + 19, note, 9, MUTED, anchor="start", italic=True)]
    elif n == "09":
        for i in range(3):
            x = 8 + i * 106
            s += [box(x, 6, 92, 30, f"Session {i + 1}", tint, size=10, bold=True)]
            s += [text(x + 46, 52, ("set up", "one feature", "one feature")[i], 9, MUTED, italic=True)]
            s += [arrow(x + 46, 60, x + 46, 84)]
            if i < 2:
                s += [arrow(x + 92, 21, x + 106, 21, MUTED, dash=True)]
        s += [box(8, 84, 304, 40, "progress notes  +  feature list  +  git log", "#ffffff", size=10)]
    elif n == "10":
        s += [box(4, 44, 78, 36, "Planner", "#ffffff", bold=True), arrow(82, 62, 112, 62), text(97, 54, "spec", 9, MUTED)]
        s += [box(112, 44, 80, 36, "Generator", tint, bold=True)]
        s += [box(236, 44, 80, 36, "Evaluator", "#ffffff", bold=True, stroke=accent)]
        s += [path("M168,44 Q214,-2 260,42"), path("M260,80 Q214,126 170,82", accent)]
        s += [text(214, 16, "running app", 9, MUTED), text(214, 118, "bugs found", 9, accent, bold=True)]
    elif n == "11":
        s += [box(112, 4, 96, 34, "Brain|harness loop", tint, size=10)]
        s += [box(8, 86, 110, 34, "Hands|sandbox, tools", "#ffffff", size=10),
              box(202, 86, 110, 34, "Session|durable event log", "#ffffff", size=10)]
        s += [arrow(140, 38, 80, 86, both=True), arrow(180, 38, 240, 86, both=True)]
        s += [text(160, 76, "swap or restart", 9, MUTED, italic=True), text(160, 88, "each one alone", 9, MUTED, italic=True)]
    elif n == "12":
        s += [box(4, 44, 58, 32, "Task", tint, bold=True)]
        for i in range(3):
            y = 8 + i * 40
            s += [arrow(62, 60, 84, y + 12), box(84, y, 54, 24, f"try {i + 1}", size=10), arrow(138, y + 12, 162, 60)]
        s += [box(162, 26, 76, 70, "Graders|code|model|human", "#ffffff", size=9)]
        s += [arrow(238, 60, 254, 60), box(254, 30, 62, 26, "pass@k", tint, size=10), box(254, 66, 62, 26, "pass^k", tint, size=10)]
    elif n == "13":
        s += [box(80, 6, 160, 118, "", tint, r=10, stroke=accent), box(108, 28, 104, 74, "", "#ffffff", r=8, dash=True)]
        s += [box(126, 48, 68, 30, "Claude", "#ffffff", bold=True)]
        s += [text(160, 22, "network wall: allowed hosts", 9, accent, bold=True),
              text(160, 116, "file wall: this folder only", 9, accent, bold=True)]
        s += [arrow(242, 40, 300, 40, MUTED), cross(272, 40, 5), text(286, 60, "other host", 9, MUTED)]
        s += [arrow(78, 90, 20, 90, MUTED), cross(48, 90, 5), text(36, 110, "~/.ssh", 9, MUTED)]
    elif n == "14":
        s += [box(2, 48, 56, 30, "Action", "#ffffff", bold=True), arrow(58, 63, 74, 63)]
        s += [box(74, 48, 60, 30, "Rules", tint, size=10), arrow(104, 48, 104, 20), text(104, 14, "safe: allow", 9, "#15803d", bold=True)]
        s += [arrow(134, 63, 150, 63), box(150, 48, 66, 30, "Fast|filter", tint, size=10)]
        s += [arrow(183, 78, 183, 102), text(183, 116, "most pass", 9, "#15803d", bold=True)]
        s += [arrow(216, 63, 234, 63, accent), text(226, 44, "flag", 9, accent, bold=True)]
        s += [box(234, 48, 82, 30, "Careful|review", "#ffffff", size=10, stroke=accent)]
        s += [arrow(275, 78, 275, 102), text(275, 116, "allow / block", 9, MUTED)]
    elif n == "15":
        rings = [(156, 62, tint, accent), (106, 36, "#ffffff", accent), (62, 16, "#ffffff", MUTED)]
        for rx, ry, fill, stroke in rings:
            s += [f'<ellipse cx="160" cy="64" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>']
        s += [text(160, 68, "approvals", 10, INK), text(160, 42, "classifiers", 10, INK),
              text(160, 22, "hard limits in the environment", 10, accent, bold=True)]
        s += [text(160, 136, "contain first, supervise second", 9, MUTED, italic=True)]
    elif n == "16":
        s += [box(2, 50, 62, 30, "Prompt", "#ffffff", size=10), text(33, 94, "encrypted", 9, accent, bold=True)]
        s += [arrow(64, 65, 84, 65), box(84, 8, 232, 116, "", "#f3f4f6", dash=True, r=8),
              text(200, 22, "inference server (untrusted)", 9, MUTED)]
        s += [box(100, 46, 100, 40, "Loader|signed + attested", tint, size=9, stroke=accent)]
        s += [arrow(200, 66, 226, 66), box(226, 50, 80, 32, "Accelerator", "#ffffff", size=10)]
        s += [box(124, 96, 64, 20, "key server", "#ffffff", size=9), arrow(156, 96, 156, 86, accent)]
    elif n == "17":
        s += [f'<line x1="40" y1="112" x2="300" y2="112" stroke="{INK}" stroke-width="1.4"/>']
        for i, (h, label, note) in enumerate(((52, "tight", "more crashes"), (60, "3x", "about the same"), (86, "no cap", "higher score"))):
            x = 64 + i * 80
            s += [f'<rect x="{x}" y="{112 - h}" width="48" height="{h}" fill="{tint}" stroke="{accent}" stroke-width="1.6"/>']
            s += [text(x + 24, 126, label, 10, INK), text(x + 24, 112 - h - 6, note, 9, MUTED)]
        s += [text(22, 70, "score", 9, MUTED), text(160, 10, "same model, same tasks", 10, accent, bold=True)]
    elif n == "18":
        s += [cylinder(118, 40, 84, 52, "shared repo")]
        for (cx, cy) in ((34, 22), (286, 22), (34, 106), (286, 106)):
            s += [circle(cx, cy, 16, "agent", tint, 9), arrow(cx + (14 if cx < 160 else -14), cy + (6 if cy < 60 else -6),
                                                         118 if cx < 160 else 202, 66, MUTED)]
        s += [box(126, 100, 68, 20, "locks/", "#ffffff", size=9), text(160, 18, "no boss", 11, accent, bold=True)]
        s += [text(160, 32, "tests steer the work", 9, MUTED, italic=True)]
    elif n == "19":
        s += [box(2, 46, 58, 34, "Live|request", "#ffffff", size=10), arrow(60, 63, 78, 63)]
        s += [box(78, 46, 52, 34, "Model|once", tint, size=10)]
        s += [arrow(130, 56, 152, 30), arrow(130, 70, 152, 96)]
        s += [box(152, 16, 74, 28, "Python (old)", "#ffffff", size=9), box(152, 82, 74, 28, "Rust (new)", tint, size=9)]
        s += [arrow(226, 30, 246, 56), arrow(226, 96, 246, 70), box(246, 46, 70, 34, "Compare|fingerprints", "#ffffff", size=9)]
        s += [text(281, 100, "no customer", 9, MUTED, italic=True), text(281, 112, "content kept", 9, MUTED, italic=True)]
    elif n == "20":
        s += [box(2, 6, 74, 26, "agents + CI", tint, size=10), box(2, 52, 74, 26, "laptops", "#ffffff", size=10)]
        s += [text(39, 100, "thin clients", 9, MUTED, italic=True)]
        s += [arrow(76, 19, 100, 50), arrow(76, 65, 100, 65)]
        s += [box(100, 50, 64, 30, "Machine|daemon", "#ffffff", size=9), arrow(164, 65, 180, 65)]
        s += [box(180, 50, 62, 30, "Regional|cache", "#ffffff", size=9), arrow(242, 65, 258, 65)]
        s += [box(258, 40, 58, 50, "Server|history|merges", tint, size=9, stroke=accent)]
        s += [text(208, 110, "fetch only what you need", 9, accent, bold=True)]
    elif n == "21":
        layers = [("4. loaded every session", tint), ("3. wiki pages", "#ffffff"), ("2. notes", "#ffffff"),
                  ("1. transcripts", "#f3f4f6")]
        for i, (label, fill) in enumerate(layers):
            w = 130 + i * 20
            s += [box(100 - w / 2, 4 + i * 30, w, 24, label, fill, size=9, bold=i == 0)]
        s += [box(212, 22, 104, 76, "Dreaming|check against log|fix notes|prune wiki", "#fef3c7", size=9, stroke=accent)]
        s += [path("M192,104 Q236,118 256,98", accent), text(250, 128, "offline", 9, accent, bold=True)]
        s += [path("M212,40 Q194,22 168,16", accent)]
        s += [path("M212,70 Q192,72 176,74", accent)]
    elif n == "22":
        s += [box(2, 46, 56, 34, "Person|sets goals", "#ffffff", size=9), arrow(58, 63, 82, 63)]
        s += [box(82, 14, 128, 98, "", tint, r=10), text(146, 28, "team of 10+", 10, accent, bold=True)]
        for r in range(3):
            for c in range(4):
                s += [circle(104 + c * 28, 50 + r * 22, 8, "", "#ffffff")]
        s += [arrow(210, 40, 232, 30), box(232, 14, 84, 28, "agents check|agents", "#ffffff", size=9)]
        s += [arrow(210, 86, 232, 96), box(232, 82, 84, 36, "identity|sandbox|compartments", "#fee2e2", size=9)]
        s += [text(146, 128, "about 43,000 agents at once", 9, MUTED, italic=True)]
    return "".join(s)


# ---------- layout ----------

def wrap(s, limit):
    words, lines, line = s.split(), [], ""
    for w in words:
        if len(line) + len(w) + (1 if line else 0) > limit:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}" if line else w
    return lines + ([line] if line else [])


def tile(x, y, t, chapter):
    n, title, what, why, status, module, card = t
    _, _, _, accent, tint = chapter
    s_ink, s_fill = STATUS[status]
    drawn = sketch(n, tint, accent)
    words = "".join(re.findall(r"<text .*?</text>", drawn))
    shapes = re.sub(r"<text .*?</text>", "", drawn)
    out = [f'<g data-tile="{n}" transform="translate({x},{y})">',
           f'<rect width="{TILE_W}" height="{TILE_H}" rx="14" fill="#ffffff" stroke="{accent}" stroke-width="2"/>',
           f'<circle cx="30" cy="30" r="17" fill="{accent}"/>', text(30, 35, n, 14, "#ffffff", bold=True),
           f'<rect x="{TILE_W - 92}" y="17" width="76" height="24" rx="12" fill="{s_fill}" stroke="{s_ink}"/>',
           text(TILE_W - 54, 33, status if status != "Partly" else "Partly", 11, s_ink, bold=True),
           f'<g transform="translate(20,56)"><g filter="url(#sketchy)">{shapes}</g>{words}</g>',
           f'<line x1="20" y1="200" x2="{TILE_W - 20}" y2="200" stroke="#e5e7eb"/>']
    title_lines = wrap(title, 34)
    ty = 224
    for line in title_lines:
        out.append(text(20, ty, line, 16, INK, anchor="start", bold=True))
        ty += 20
    for line in wrap(what, 52):
        out.append(text(20, ty, line, 12, INK, anchor="start"))
        ty += 16
    ty += 4
    why_lines = wrap("Why: " + why, 52)
    for i, line in enumerate(why_lines):
        if i == 0:
            out.append(f'<text x="20" y="{ty}" font-size="12" fill="{accent}"><tspan font-weight="700">Why:</tspan>'
                       f'{escape(line[4:])}</text>')
        else:
            out.append(text(20, ty, line, 12, accent, anchor="start"))
        ty += 16
    foot = f"Module {module}  ·  " + (f"card {n}" if card else "already in the course")
    out.append(text(20, TILE_H - 16, foot, 11, MUTED, anchor="start"))
    out.append("</g>")
    return "".join(out)


def build() -> str:
    rows = len(CHAPTERS)
    height = HEADER_H + rows * (BAND_H + TILE_H + GAP) + FOOTER_H
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
           f'font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img" '
           f'aria-label="Gallery of 22 Anthropic engineering articles, drawn as sketches">',
           "<title>Anthropic engineering, one page: 22 articles as sketches</title>",
           "<defs>",
           '<marker id="head" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker>',
           '<marker id="head-start" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker>',
           '<filter id="sketchy" x="-5%" y="-5%" width="110%" height="110%">'
           '<feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="7"/>'
           '<feDisplacementMap in="SourceGraphic" scale="1.6"/></filter>',
           "</defs>",
           f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
           text(MARGIN, 64, "Anthropic engineering, one page", 34, INK, anchor="start", bold=True),
           text(MARGIN, 96, "22 articles, each as one sketch: what it shows, why you need it, and where the course teaches it.",
                16, MUTED, anchor="start"),
           text(MARGIN, 124, "Original sketches for teaching. Each tile links to its full article on anthropic.com from gallery.md.",
                13, MUTED, anchor="start", italic=True)]
    lx = WIDTH - MARGIN - 330
    for i, (label, (ink, fill)) in enumerate(STATUS.items()):
        x = lx + i * 112
        word = {"Taught": "Taught", "Partly": "Partly taught", "New": "New card"}[label]
        out += [f'<rect x="{x}" y="50" width="104" height="26" rx="13" fill="{fill}" stroke="{ink}"/>',
                text(x + 52, 67, word, 12, ink, bold=True)]
    y = HEADER_H
    for c, chapter in enumerate(CHAPTERS):
        num, name, tag, accent, tint = chapter
        out += [f'<rect x="{MARGIN}" y="{y}" width="{WIDTH - 2 * MARGIN}" height="{BAND_H - 10}" rx="8" fill="{tint}"/>',
                text(MARGIN + 16, y + 24, f"Chapter {num}. {name}", 18, accent, anchor="start", bold=True),
                text(MARGIN + 40 + len(f"Chapter {num}. {name}") * 11, y + 24, tag, 14, MUTED, anchor="start", italic=True)]
        y += BAND_H
        for i, t in enumerate(TILES[c * COLS:(c + 1) * COLS]):
            out.append(tile(MARGIN + i * (TILE_W + GAP), y, t, chapter))
        y += TILE_H + GAP
    out.append(text(WIDTH / 2, height - 30,
                    "Status: Taught = already in My-Anthropic-Training · Partly = part of it is taught · "
                    "New = new card in cards/. Numbers follow the guide's README table.", 12, MUTED))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> int:
    svg = build()
    if "--check" in sys.argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == svg
        print("gallery SVG is up to date" if same else "gallery SVG is out of date: run python tools/build_gallery.py")
        return 0 if same else 1
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT.relative_to(HERE)} ({len(TILES)} tiles)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
