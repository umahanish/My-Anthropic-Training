"use strict";
// Builds one editable PowerPoint deck per module from the files in content/.
// Run from this folder:  npm install  then  npm run build
// Each deck is written next to its module's learner guide (see DECKS below).
// The look follows Training/AI-Fluency/AI_Fluency_Session1_4D_Framework.pptx:
// navy, coral and teal, Cambria headings, Calibri body, white icons in coloured circles.

const fs = require("node:fs");
const path = require("node:path");
const PptxGenJS = require("pptxgenjs");
const JSZip = require("jszip");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const Lu = require("react-icons/lu");

const REPO_ROOT = path.resolve(__dirname, "..", "..");
const CONTENT_DIR = path.join(__dirname, "content");

// Content file -> deck file, relative to the repository root.
const DECKS = {
  "m01.json": "Training/GENAI-AI-ML/GenAI_Foundations_Session1_Slides.pptx",
  "m02.json": "Training/Claude-Platform-Mastery/Claude_Course_Session2_Platform_Mastery_Slides.pptx",
  "m03.json": "Training/Prompt-Engineering-and-Evaluation/Claude_Course_Session3_Prompt_Engineering_Slides.pptx",
  "m04.json": "Training/Building with the Claude API/Claude_Course_Session4_Claude_API_Slides.pptx",
  "m05.json": "Training/RAG/Claude_Course_Session5_RAG_Slides.pptx",
  "m06.json": "Training/MCP/Claude_Course_Session6_MCP_Slides.pptx",
  "m07.json": "Training/Claude-code/Claude_Course_Session7_Claude_Code_Slides.pptx",
  "m08.json": "Training/Agentic Systems & Workflow Architecture/Claude_Course_Session8_Agentic_Systems_Slides.pptx",
  "m09.json": "Training/Enterprise Integration & Deployment/Claude_Course_Session9_Enterprise_Integration_Slides.pptx",
  "m10.json": "Training/Observability, Guardrails & the AI-Native Operating Model/Claude_Course_Session10_Observability_Guardrails_Slides.pptx",
};

// Theme colours, the same palette as the AI Fluency deck. Change them here to restyle every deck.
const THEME = {
  name: "Claude Architect Course",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1B1F3B", // body text, lab slide background
    lt1: "FFFFFF",
    dk2: "141B41", // navy: titles, dividers
    lt2: "F3F4F8", // neutral card
    accent1: "FF6B4A", // coral
    accent2: "00C9A7", // teal
    accent3: "028A70", // dark teal (text on teal tint)
    accent4: "6B7089", // muted grey
    accent5: "FFF1EC", // coral tint
    accent6: "E7FBF6", // teal tint
    hlink: "028A70",
    folHlink: "6B7089",
  },
};

const ICONS = {
  lab: Lu.LuFlaskConical, shield: Lu.LuShieldCheck, plug: Lu.LuPlug, database: Lu.LuDatabase,
  bot: Lu.LuBot, workflow: Lu.LuWorkflow, terminal: Lu.LuTerminal, search: Lu.LuSearch,
  gauge: Lu.LuGauge, layers: Lu.LuLayers, key: Lu.LuKeyRound, document: Lu.LuFileText,
  eye: Lu.LuEye, cloud: Lu.LuCloud, users: Lu.LuUsers, lock: Lu.LuLock, code: Lu.LuCode,
  bug: Lu.LuBug, lightbulb: Lu.LuLightbulb, puzzle: Lu.LuPuzzle, git: Lu.LuGitBranch,
  compass: Lu.LuCompass, coins: Lu.LuCoins, clock: Lu.LuClock, settings: Lu.LuSettings,
  route: Lu.LuRoute, server: Lu.LuServer, warning: Lu.LuTriangleAlert, check: Lu.LuCircleCheck,
  message: Lu.LuMessageSquare, chart: Lu.LuChartBar, flag: Lu.LuFlag, target: Lu.LuTarget,
  book: Lu.LuBookOpen, wrench: Lu.LuWrench, repeat: Lu.LuRepeat, network: Lu.LuNetwork,
  brain: Lu.LuBrain, scale: Lu.LuScale, sparkles: Lu.LuSparkles, checklist: Lu.LuListChecks,
  rocket: Lu.LuRocket, building: Lu.LuBuilding2, folder: Lu.LuFolderOpen, zap: Lu.LuZap,
  activity: Lu.LuActivity, split: Lu.LuSplit, hammer: Lu.LuHammer, globe: Lu.LuGlobe,
  monitor: Lu.LuMonitor, package: Lu.LuPackage,
};

const W = 13.333; // LAYOUT_WIDE
const M = 0.5; // side margin
const CW = W - 2 * M; // content width
const TOP = 1.55; // content starts below the title
const BOTTOM = 6.95; // content ends above the footer

const iconCache = new Map();
async function iconPng(name) {
  if (!iconCache.has(name)) {
    const Icon = ICONS[name] || Lu.LuSparkles;
    const svg = ReactDOMServer.renderToStaticMarkup(
      React.createElement(Icon, { color: "#FFFFFF", size: 256, strokeWidth: 1.75 })
    );
    const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
    iconCache.set(name, "image/png;base64," + buf.toString("base64"));
  }
  return iconCache.get(name);
}

// A white icon inside a filled circle: the motif used on every slide.
async function iconCircle(slide, C, name, x, y, d, fill, objectName) {
  slide.addShape("ellipse", { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: objectName + " circle" });
  const pad = d * 0.25;
  slide.addImage({ data: await iconPng(name), x: x + pad, y: y + pad, w: d - 2 * pad, h: d - 2 * pad, altText: name + " icon", objectName: objectName + " icon" });
}

function numberCircle(slide, C, n, x, y, d, fill, textColor) {
  slide.addText(String(n), {
    shape: "ellipse", x, y, w: d, h: d, fill: { color: fill }, line: { color: fill },
    color: textColor, fontSize: 13, bold: true, align: "center", valign: "middle", margin: 0,
    objectName: "Number " + n,
  });
}

function shadow() {
  return { type: "outer", color: "1B1F3B", opacity: 0.12, blur: 6, offset: 2, angle: 90 };
}

function defineLayouts(pres, C, deck) {
  const footer = `${deck.footer} · Module ${deck.module}`;
  const footerObjs = (color) => [
    { text: { text: footer, options: { x: M, y: 7.12, w: 8, h: 0.3, fontSize: 10, color, margin: 0 } } },
  ];
  const kicker = (color) => ({
    placeholder: { options: { name: "kicker", type: "body", x: M, y: 0.14, w: CW, h: 0.3, align: "left", fontSize: 12, bold: true, color, charSpacing: 2, margin: 0, valign: "middle" }, text: "" },
  });
  const title = (color, w = CW, size = 32) => ({
    placeholder: { options: { name: "title", type: "title", x: M, y: 0.42, w, h: 0.75, align: "left", fontSize: size, bold: true, color, fontFace: THEME.headFontFace, margin: 0, valign: "middle" }, text: "" },
  });
  const num = (color) => ({ x: 12.33, y: 7.12, w: 0.5, h: 0.3, fontSize: 10, color, align: "right" });

  pres.defineSlideMaster({
    title: "Content",
    background: { color: C.background1 },
    objects: [kicker(C.accent1), title(C.text2), ...footerObjs(C.accent4)],
    slideNumber: num(C.accent4),
  });
  // Lab titles share their line with the timer and the lab icon; long ones use a smaller size.
  for (const [name, size] of [["Lab", 32], ["Lab long title", 26]]) {
    pres.defineSlideMaster({
      title: name,
      background: { color: C.text1 },
      objects: [kicker(C.accent2), title(C.background1, CW - 2.75, size), ...footerObjs("A9ADC4")],
      slideNumber: num("A9ADC4"),
    });
  }
  const centred = (name, y, h, size, color, opts = {}) => ({
    placeholder: { options: { name, type: name === "title" ? "title" : "body", x: 1.5, y, w: W - 3, h, fontSize: size, color, align: "center", valign: "middle", margin: 0, ...opts }, text: "" },
  });
  pres.defineSlideMaster({
    title: "Cover",
    background: { color: C.text2 },
    objects: [
      centred("title", 1.35, 0.95, coverTitleSize(deck.deckTitle), C.background1, { bold: true, fontFace: THEME.headFontFace, charSpacing: 2 }),
      centred("subtitle", 2.35, 0.5, 20, C.accent2),
      centred("audience", 6.55, 0.4, 11, "A9ADC4", { charSpacing: 2 }),
    ],
  });
  pres.defineSlideMaster({
    title: "Section",
    background: { color: C.text2 },
    objects: [
      centred("kicker", 2.05, 0.35, 12, C.accent2, { bold: true, charSpacing: 3 }),
      centred("title", 4.05, 0.8, 34, C.background1, { bold: true, fontFace: THEME.headFontFace }),
      centred("subtitle", 4.9, 0.45, 16, "A9ADC4"),
      ...footerObjs("A9ADC4"),
    ],
    slideNumber: num("A9ADC4"),
  });
  pres.defineSlideMaster({
    title: "Closing",
    background: { color: C.text2 },
    objects: [
      centred("title", 3.0, 0.9, 40, C.background1, { bold: true, fontFace: THEME.headFontFace }),
      centred("body", 4.0, 0.9, 18, "D5D8E6"),
      centred("next", 5.9, 0.4, 13, C.accent2, { bold: true }),
      ...footerObjs("A9ADC4"),
    ],
    slideNumber: num("A9ADC4"),
  });
}

function header(slide, s) {
  if (s.kicker) slide.addText(s.kicker, { placeholder: "kicker" });
  slide.addText(s.title, { placeholder: "title" });
}

// Bottom callout strip in a tinted rounded box; returns the y where it starts.
async function callout(slide, C, text, tone = "coral") {
  const h = 0.75;
  const y = BOTTOM - h;
  const fill = tone === "coral" ? C.accent5 : C.accent6;
  slide.addShape("roundRect", { x: M, y, w: CW, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.08, objectName: "Callout box" });
  await iconCircle(slide, C, tone === "coral" ? "lightbulb" : "check", M + 0.2, y + 0.14, 0.47, tone === "coral" ? C.accent1 : C.accent2, "Callout");
  slide.addText(text, { x: M + 0.85, y, w: CW - 1.05, h, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: "Callout text" });
  return y;
}

const R = {
  async objectives(slide, s, C) {
    slide.addText("LEARNING OBJECTIVES", { placeholder: "kicker" });
    slide.addText(s.title, { placeholder: "title" });
    const n = s.items.length;
    const gap = 0.15;
    const h = Math.min(0.78, (BOTTOM - TOP - gap * (n - 1)) / n);
    for (let i = 0; i < n; i++) {
      const y = TOP + i * (h + gap);
      slide.addShape("roundRect", { x: M, y, w: CW, h, fill: { color: i % 2 ? C.background1 : C.background2 }, line: { color: C.background2 }, rectRadius: 0.06, shadow: shadow(), objectName: `Objective ${i + 1} card` });
      numberCircle(slide, C, i + 1, M + 0.2, y + (h - 0.45) / 2, 0.45, C.accent2, C.text2);
      slide.addText(s.items[i], { x: M + 0.9, y, w: CW - 1.1, h, fontSize: 16, color: C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: `Objective ${i + 1}` });
    }
  },

  async agenda(slide, s, C) {
    header(slide, { kicker: s.kicker || "TODAY'S SESSION", title: s.title });
    const n = s.items.length;
    const step = CW / n;
    const d = 0.95;
    const cy = 2.45;
    slide.addShape("line", { x: M + step / 2, y: cy + d / 2, w: step * (n - 1), h: 0, line: { color: "D5D8E6", width: 2 }, objectName: "Agenda line" });
    for (let i = 0; i < n; i++) {
      const cx = M + step * i + step / 2;
      await iconCircle(slide, C, s.items[i].icon, cx - d / 2, cy, d, C.text2, `Agenda ${i + 1}`);
      numberCircle(slide, C, i + 1, cx + d / 2 - 0.2, cy - 0.12, 0.34, C.accent2, C.text2);
      slide.addText(s.items[i].label, { x: cx - step / 2 + 0.05, y: cy + d + 0.2, w: step - 0.1, h: 0.9, fontSize: 15, bold: true, color: C.text2, align: "center", valign: "top", margin: 0, isTextBox: true, objectName: `Agenda ${i + 1} label` });
    }
    if (s.callout) {
      const h = 0.8;
      const y = 5.4;
      slide.addShape("roundRect", { x: 2.2, y, w: W - 4.4, h, fill: { color: C.accent5 }, line: { color: C.accent5 }, rectRadius: 0.08, objectName: "Agenda callout box" });
      await iconCircle(slide, C, "lab", 2.4, y + 0.15, 0.5, C.accent1, "Agenda callout");
      slide.addText(s.callout, { x: 3.1, y, w: W - 5.5, h, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: "Agenda callout text" });
    }
  },

  async section(slide, s, C) {
    if (s.kicker) slide.addText(s.kicker, { placeholder: "kicker" });
    slide.addShape("ellipse", { x: W / 2 - 0.65, y: 2.6, w: 1.3, h: 1.3, fill: { color: C.text2 }, line: { color: C.accent2, width: 2 }, objectName: "Section icon ring" });
    slide.addImage({ data: await iconPng(s.icon), x: W / 2 - 0.35, y: 2.9, w: 0.7, h: 0.7, altText: s.icon + " icon", objectName: "Section icon" });
    slide.addText(s.title, { placeholder: "title" });
    if (s.subtitle) slide.addText(s.subtitle, { placeholder: "subtitle" });
  },

  async cards(slide, s, C) {
    header(slide, s);
    const tone = {
      teal: { fill: C.accent6, icon: C.accent2, head: C.accent3 },
      coral: { fill: C.accent5, icon: C.accent1, head: C.accent1 },
      neutral: { fill: C.background2, icon: C.text2, head: C.text2 },
    }[s.tone || "neutral"];
    const n = s.cards.length;
    const bottom = s.callout ? BOTTOM - 0.75 - 0.3 : BOTTOM;
    const cols = n <= 3 ? n : n === 4 ? 2 : 3;
    const rows = Math.ceil(n / cols);
    const gap = 0.3;
    const cw = (CW - gap * (cols - 1)) / cols;
    const ch = (bottom - TOP - gap * (rows - 1)) / rows;
    for (let i = 0; i < n; i++) {
      const c = s.cards[i];
      const x = M + (i % cols) * (cw + gap);
      const y = TOP + Math.floor(i / cols) * (ch + gap);
      slide.addShape("roundRect", { x, y, w: cw, h: ch, fill: { color: tone.fill }, line: { color: tone.fill }, rectRadius: 0.06, shadow: shadow(), objectName: `Card ${i + 1}` });
      if (rows === 1) {
        // Tall card: icon on top, heading, then body.
        await iconCircle(slide, C, c.icon, x + 0.3, y + 0.3, 0.7, tone.icon, `Card ${i + 1}`);
        slide.addText(c.heading, { x: x + 0.3, y: y + 1.15, w: cw - 0.6, h: 0.5, fontSize: 18, bold: true, fontFace: THEME.headFontFace, color: tone.head, margin: 0, valign: "middle", isTextBox: true, objectName: `Card ${i + 1} heading` });
        slide.addText(c.body, { x: x + 0.3, y: y + 1.75, w: cw - 0.6, h: ch - 1.95, fontSize: 15, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true, objectName: `Card ${i + 1} body` });
      } else {
        // Grid card: icon beside the heading.
        await iconCircle(slide, C, c.icon, x + 0.22, y + 0.22, 0.55, tone.icon, `Card ${i + 1}`);
        slide.addText(c.heading, { x: x + 0.92, y: y + 0.22, w: cw - 1.1, h: 0.55, fontSize: 16, bold: true, fontFace: THEME.headFontFace, color: tone.head, margin: 0, valign: "middle", isTextBox: true, objectName: `Card ${i + 1} heading` });
        slide.addText(c.body, { x: x + 0.25, y: y + 0.9, w: cw - 0.45, h: ch - 1.05, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: `Card ${i + 1} body` });
      }
    }
    if (s.callout) await callout(slide, C, s.callout, s.tone === "coral" ? "coral" : "teal");
  },

  async compare(slide, s, C) {
    header(slide, s);
    const gap = 0.43;
    const cw = (CW - gap) / 2;
    const h = BOTTOM - TOP - 0.35;
    const sides = [
      { d: s.left, fill: C.accent5, icon: C.accent1, head: C.accent1, name: "warning" },
      { d: s.right, fill: C.accent6, icon: C.accent2, head: C.accent3, name: "check" },
    ];
    for (let i = 0; i < 2; i++) {
      const { d, fill, icon, head, name } = sides[i];
      const x = M + i * (cw + gap);
      slide.addShape("roundRect", { x, y: TOP, w: cw, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.06, shadow: shadow(), objectName: (i ? "Right" : "Left") + " panel" });
      await iconCircle(slide, C, name, x + 0.45, TOP + 0.38, 0.75, icon, (i ? "Right" : "Left") + " panel");
      slide.addText(d.heading.toUpperCase(), { x: x + 1.35, y: TOP + 0.45, w: cw - 1.6, h: 0.6, fontSize: 19, bold: true, fontFace: THEME.headFontFace, color: head, margin: 0, valign: "middle", isTextBox: true, objectName: (i ? "Right" : "Left") + " heading" });
      slide.addText(d.body, { x: x + 0.45, y: TOP + 1.45, w: cw - 0.9, h: h - (d.footnote ? 2.65 : 1.75), fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: (i ? "Right" : "Left") + " body" });
      if (d.footnote) {
        slide.addText(d.footnote, { x: x + 0.45, y: TOP + h - 1.05, w: cw - 0.9, h: 0.8, fontSize: 12.5, italic: true, color: C.accent4, margin: 0, valign: "middle", isTextBox: true, objectName: (i ? "Right" : "Left") + " footnote" });
      }
    }
  },

  async rows(slide, s, C) {
    header(slide, s);
    const n = s.rows.length;
    const gap = 0.2;
    const h = Math.min(1.0, (BOTTOM - TOP - gap * (n - 1)) / n);
    for (let i = 0; i < n; i++) {
      const r = s.rows[i];
      const y = TOP + i * (h + gap);
      slide.addShape("roundRect", { x: M, y, w: CW, h, fill: { color: i % 2 ? C.background1 : C.background2 }, line: { color: C.background2 }, rectRadius: 0.06, shadow: shadow(), objectName: `Row ${i + 1}` });
      await iconCircle(slide, C, r.icon, M + 0.25, y + (h - 0.55) / 2, 0.55, C.text2, `Row ${i + 1}`);
      slide.addText(r.label, { x: M + 1.0, y, w: 2.9, h, fontSize: 16, bold: true, color: C.text2, margin: 0, valign: "middle", isTextBox: true, objectName: `Row ${i + 1} label` });
      slide.addText(r.text, { x: M + 4.0, y, w: CW - 4.2, h, fontSize: 15, color: C.text1, margin: 0, valign: "middle", isTextBox: true, objectName: `Row ${i + 1} text` });
    }
  },

  async flow(slide, s, C) {
    header(slide, s);
    const n = s.steps.length;
    const step = CW / n;
    const d = 0.95;
    const cy = s.callout ? 2.0 : 2.3;
    const fills = [C.text2, C.accent2, C.accent1];
    slide.addShape("line", { x: M + step / 2, y: cy + d / 2, w: step * (n - 1), h: 0, line: { color: "D5D8E6", width: 2, endArrowType: "triangle" }, objectName: "Flow line" });
    for (let i = 0; i < n; i++) {
      const st = s.steps[i];
      const cx = M + step * i + step / 2;
      await iconCircle(slide, C, st.icon, cx - d / 2, cy, d, fills[i % 3], `Step ${i + 1}`);
      slide.addText(st.label, { x: cx - step / 2 + 0.1, y: cy + d + 0.2, w: step - 0.2, h: 0.5, fontSize: 16, bold: true, color: C.text2, align: "center", margin: 0, valign: "middle", isTextBox: true, objectName: `Step ${i + 1} label` });
      slide.addText(st.text, { x: cx - step / 2 + 0.15, y: cy + d + 0.75, w: step - 0.3, h: 1.3, fontSize: 14, color: C.accent4, align: "center", margin: 0, valign: "top", isTextBox: true, objectName: `Step ${i + 1} text` });
    }
    if (s.callout) await callout(slide, C, s.callout, "coral");
  },

  async table(slide, s, C) {
    header(slide, s);
    const cols = s.headers.length;
    // Width of each column follows the longest text in it.
    const longest = s.headers.map((h, i) => Math.max(h.length, ...s.rows.map((r) => r[i].length)));
    const total = longest.reduce((a, b) => a + Math.max(b, 12), 0);
    const colW = longest.map((l) => (CW * Math.max(l, 12)) / total);
    const head = s.headers.map((h) => ({ text: h, options: { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: 15 } }));
    const body = s.rows.map((r, ri) => r.map((cell, ci) => ({
      text: cell,
      options: { color: C.text1, bold: ci === 0, fill: { color: ri % 2 ? C.background1 : C.background2 }, fontSize: 14 },
    })));
    const rowH = Math.min(0.75, (BOTTOM - TOP - 0.2) / (s.rows.length + 1));
    slide.addTable([head, ...body], {
      x: M, y: TOP, w: CW, colW, rowH, valign: "middle", margin: [4, 8, 4, 8],
      border: { type: "solid", pt: 0.75, color: "D5D8E6" }, autoPage: false, objectName: "Table",
    });
    if (cols < 2) throw new Error("table needs two columns");
  },

  async code(slide, s, C) {
    header(slide, s);
    const lines = s.code.split("\n").length;
    const h = Math.min(4.4, 0.215 * lines + 0.6);
    slide.addShape("roundRect", { x: M, y: TOP, w: CW, h, fill: { color: C.text1 }, line: { color: C.text1 }, rectRadius: 0.06, objectName: "Code panel" });
    slide.addText((s.language || "code").toUpperCase(), { x: W - M - 1.3, y: TOP + 0.12, w: 1.1, h: 0.3, fontSize: 10, bold: true, color: C.accent2, align: "right", margin: 0, charSpacing: 2, isTextBox: true, objectName: "Code language" });
    slide.addText(s.code, { x: M + 0.3, y: TOP + 0.25, w: CW - 1.6, h: h - 0.4, fontFace: "Courier New", fontSize: 13, color: "E6E8F2", margin: 0, valign: "top", lineSpacingMultiple: 1.05, isTextBox: true, objectName: "Code" });
    if (s.caption) {
      const y = TOP + h + 0.3;
      const ch = Math.min(0.85, BOTTOM - y);
      slide.addShape("roundRect", { x: M, y, w: CW, h: ch, fill: { color: C.accent6 }, line: { color: C.accent6 }, rectRadius: 0.06, objectName: "Caption box" });
      await iconCircle(slide, C, "lightbulb", M + 0.2, y + (ch - 0.47) / 2, 0.47, C.accent2, "Caption");
      slide.addText(s.caption, { x: M + 0.85, y, w: CW - 1.05, h: ch, fontSize: 14, color: C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: "Caption" });
    }
  },

  async lab(slide, s, C) {
    header(slide, s);
    await iconCircle(slide, C, "lab", W - M - 0.95, 0.3, 0.95, C.accent1, "Lab");
    if (s.minutes) {
      slide.addText(`${s.minutes} MIN`, { shape: "roundRect", x: W - M - 2.35, y: 0.55, w: 1.2, h: 0.42, rectRadius: 0.2, fill: { color: C.accent2 }, line: { color: C.accent2 }, fontSize: 12, bold: true, color: C.text2, align: "center", valign: "middle", margin: 0, objectName: "Lab minutes" });
    }
    const panel = (y, h, label, text, labelColor, name) => {
      slide.addShape("roundRect", { x: M, y, w: CW, h, fill: { color: C.background1, transparency: 90 }, line: { color: C.background1, transparency: 90 }, rectRadius: 0.06, objectName: name + " panel" });
      slide.addText([
        { text: label + ":  ", options: { bold: true, color: labelColor } },
        { text, options: { color: "E6E8F2", italic: name === "Debrief" } },
      ], { x: M + 0.3, y, w: CW - 0.6, h, fontSize: 14, valign: "middle", margin: 0, isTextBox: true, objectName: name });
    };
    panel(1.4, 0.65, "Objective", s.objective, C.accent2, "Objective");
    const n = s.steps.length;
    const top = 2.3;
    const bottom = s.debrief ? 6.05 : 6.9;
    const h = Math.min(0.7, (bottom - top) / n);
    for (let i = 0; i < n; i++) {
      const y = top + i * h;
      numberCircle(slide, C, i + 1, M + 0.05, y + (h - 0.4) / 2, 0.4, C.accent2, C.text2);
      slide.addText(s.steps[i], { x: M + 0.7, y, w: CW - 0.8, h, fontSize: 14.5, color: "E6E8F2", valign: "middle", margin: 0, isTextBox: true, objectName: `Lab step ${i + 1}` });
    }
    if (s.debrief) panel(6.2, 0.65, "Debrief", s.debrief, C.accent1, "Debrief");
  },

  async stats(slide, s, C) {
    header(slide, s);
    const n = s.stats.length;
    const gap = 0.3;
    const cw = (CW - gap * (n - 1)) / n;
    const h = s.callout ? 3.4 : 4.2;
    for (let i = 0; i < n; i++) {
      const x = M + i * (cw + gap);
      const y = TOP + 0.2;
      slide.addShape("roundRect", { x, y, w: cw, h, fill: { color: i % 2 ? C.accent5 : C.accent6 }, line: { color: i % 2 ? C.accent5 : C.accent6 }, rectRadius: 0.06, shadow: shadow(), objectName: `Stat ${i + 1} card` });
      slide.addText(s.stats[i].value, { x: x + 0.2, y: y + 0.4, w: cw - 0.4, h: 1.4, fontSize: statSize(s.stats[i].value, n), bold: true, fontFace: THEME.headFontFace, color: i % 2 ? C.accent1 : C.accent3, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `Stat ${i + 1} value` });
      slide.addText(s.stats[i].label, { x: x + 0.3, y: y + 1.95, w: cw - 0.6, h: h - 2.2, fontSize: 15, color: C.text1, align: "center", valign: "top", margin: 0, isTextBox: true, objectName: `Stat ${i + 1} label` });
    }
    if (s.callout) await callout(slide, C, s.callout, "teal");
  },

  async closing(slide, s, C) {
    await iconCircle(slide, C, "flag", W / 2 - 0.55, 1.55, 1.1, C.accent2, "Closing");
    slide.addText(s.title, { placeholder: "title" });
    slide.addText(s.text, { placeholder: "body" });
    if (s.next) slide.addText(s.next, { placeholder: "next" });
  },
};

// Big numbers shrink when the cards are narrow or the value is long, so they stay on one line.
function statSize(value, cards) {
  const base = cards >= 4 ? 44 : 54;
  return value.length > 5 ? Math.round(base * 0.72) : base;
}

const LAYOUT_FOR = { lab: "Lab", section: "Section", closing: "Closing" };

// Long deck titles drop a size so they stay on one line above the subtitle.
function coverTitleSize(title) {
  if (title.length > 28) return 28;
  if (title.length > 22) return 34;
  return 44;
}

async function cover(pres, C, deck) {
  const slide = pres.addSlide({ masterName: "Cover", sectionTitle: "Introduction" });
  slide.addText(deck.deckTitle, { placeholder: "title" });
  slide.addText(deck.deckSubtitle, { placeholder: "subtitle" });
  slide.addText(deck.audience, { placeholder: "audience" });
  const n = deck.coverIcons.length;
  const step = 1.9;
  const x0 = W / 2 - (step * (n - 1)) / 2;
  for (let i = 0; i < n; i++) {
    const cx = x0 + step * i;
    slide.addShape("ellipse", { x: cx - 0.45, y: 3.7, w: 0.9, h: 0.9, fill: { color: C.text2 }, line: { color: C.accent2, width: 1.5 }, objectName: `Cover icon ${i + 1} ring` });
    slide.addImage({ data: await iconPng(deck.coverIcons[i].icon), x: cx - 0.24, y: 3.91, w: 0.48, h: 0.48, altText: deck.coverIcons[i].icon + " icon", objectName: `Cover icon ${i + 1}` });
    slide.addText(deck.coverIcons[i].label, { x: cx - 0.9, y: 4.75, w: 1.8, h: 0.35, fontSize: 12, color: "D5D8E6", align: "center", margin: 0, isTextBox: true, objectName: `Cover label ${i + 1}` });
  }
  slide.addNotes(`Welcome learners to Module ${deck.module}: ${deck.footer}. Introduce yourself, confirm everyone has the access and setup listed in the module README, and set expectations: most of the time is hands-on.`);
}

// pptxgenjs writes Office's stock colour scheme; replace it with THEME.colors.
async function applyTheme(file) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const part = "ppt/theme/theme1.xml";
  const slots = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
  const scheme = `<a:clrScheme name="${THEME.name}">` + slots.map((k) => `<a:${k}><a:srgbClr val="${THEME.colors[k]}"/></a:${k}>`).join("") + "</a:clrScheme>";
  const xml = (await zip.file(part).async("string"))
    .replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, () => scheme)
    .replace(/(<a:(?:theme|fontScheme)\b[^>]*?\bname=")[^"]*"/g, (_, h) => `${h}${THEME.name}"`);
  zip.file(part, xml);
  for (const name of Object.keys(zip.files)) if (zip.files[name].dir) delete zip.files[name];
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

async function buildDeck(contentFile, outRel) {
  const deck = JSON.parse(fs.readFileSync(path.join(CONTENT_DIR, contentFile), "utf8"));
  const pres = new PptxGenJS();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = `${deck.footer}: Module ${deck.module} slides`;
  pres.subject = `Claude Architect course, Module ${deck.module}`;
  pres.author = "Course trainer";
  const C = pres.SchemeColor;
  defineLayouts(pres, C, deck);

  pres.addSection({ title: "Introduction" });
  await cover(pres, C, deck);
  let section = "Introduction";
  for (const s of deck.slides) {
    if (s.type === "section") {
      section = s.title;
      pres.addSection({ title: section });
    } else if (s.type === "closing") {
      section = "Wrap-up";
      pres.addSection({ title: section });
    }
    let layout = LAYOUT_FOR[s.type] || "Content";
    if (layout === "Lab" && s.title.length > 36) layout = "Lab long title";
    const slide = pres.addSlide({ masterName: layout, sectionTitle: section });
    const render = R[s.type];
    if (!render) throw new Error(`${contentFile}: unknown slide type ${s.type}`);
    await render(slide, s, C);
    if (s.notes) slide.addNotes(s.notes);
  }
  const out = path.join(REPO_ROOT, outRel);
  await pres.writeFile({ fileName: out });
  await applyTheme(out);
  return out;
}

async function main() {
  for (const [file, out] of Object.entries(DECKS)) {
    const written = await buildDeck(file, out);
    console.log("wrote", path.relative(REPO_ROOT, written));
  }
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
