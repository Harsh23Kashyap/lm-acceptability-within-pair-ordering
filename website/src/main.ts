import "@fontsource/charis-sil/latin-400.css";
import "@fontsource/source-sans-3/latin-400.css";
import "@fontsource/source-sans-3/latin-600.css";
import "./base.css";
import "./style.css";
import { loadData, type Case, type Claim, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const PREFS_KEY = "minimal-pair-check-prefs";
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

function svgEl(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function evidenceFiles(c: Claim): string {
  return [...new Set(c.evidence.map((e) => e.split("#")[0]))].join(", ");
}

// A claim set as a numbered example with its gloss line: evidence label, then the files it was read from.
function glossItem(c: Claim, rejected: boolean): HTMLLIElement {
  const li = el("li", "gloss-item");
  li.dataset.claim = c.id;
  li.append(el("span", "ex-num", `(${c.id})`));
  const line = el("p", "ex-line");
  if (rejected) {
    const mark = el("span", "judgement", "*");
    mark.setAttribute("aria-hidden", "true");
    line.append(mark, " ");
  }
  line.append(c.id === "C5"
    ? 'The interval is entirely above zero, and its upper end exceeds the 0.04 margin. The sealed rule classified the result as "refuted: MORCELA orders pairs better than SLOR" at 5 of 5 seeds.'
    : c.text);
  const gloss = el("p", "ex-gloss");
  gloss.append(el("span", "gloss-label", c.label), el("span", "gloss-src", evidenceFiles(c)));
  li.append(line, gloss);
  return li;
}

function fillGlosses(root: ParentNode, claims: Map<string, Claim>, rejectedClaim: string): void {
  root.querySelectorAll<HTMLOListElement>("ol.gloss[data-claims]").forEach((ol) => {
    ol.replaceChildren(...ol.dataset.claims!.split(" ").map((id) => {
      const c = claims.get(id);
      if (!c) throw new Error(`claim ${id} missing from data`);
      return glossItem(c, id === rejectedClaim);
    }));
  });
}

function measureList(dl: HTMLElement, c: Case): void {
  dl.replaceChildren();
  for (const m of c.measures) {
    const dt = el("dt", undefined, m.label);
    const dd = el("dd");
    dd.append(el("span", "value", m.value), " ", el("span", "cite", `(${m.claim})`));
    dl.append(dt, dd);
  }
}

function render(data: StudyData): void {
  const claims = new Map(data.claims.map((c) => [c.id, c]));
  const cases = new Map(data.cases.map((c) => [c.id, c]));
  const rejected = data.cases.find((c) => c.verdict?.mark === "*")?.verdict?.claim ?? "";
  fillGlosses(app, claims, rejected);
  app.querySelectorAll<HTMLElement>("[data-measures]").forEach((dl) => measureList(dl, cases.get(dl.dataset.measures!)!));

  const ids = data.cases.map((c) => c.id);
  const prefs = readPrefs(PREFS_KEY, { selected: ids[0], compare: ids[1] });
  let selected = ids.includes(prefs.selected) ? prefs.selected : ids[0];
  let compare = ids.includes(prefs.compare) && prefs.compare !== selected ? prefs.compare : ids.find((i) => i !== selected)!;

  const caseBox = document.querySelector<HTMLElement>("#cases")!;
  caseBox.replaceChildren();
  const compareSel = document.querySelector<HTMLSelectElement>("#compare-with")!;
  const buttons = data.cases.map((c) => {
    const b = el("button", "case");
    b.type = "button";
    b.dataset.case = c.id;
    b.append(el("span", "case-title", c.title), el("span", "case-meta", c.verdict ? `${c.verdict.mark ? "* " : ""}${c.verdict.text}` : c.role));
    b.onclick = () => choose(c.id);
    caseBox.append(b);
    return b;
  });

  function panel(target: HTMLElement, c: Case, slot: "a" | "b"): void {
    target.replaceChildren();
    const h = el("h3", "panel-title", c.title);
    h.id = `panel-${slot}-title`;
    const kicker = el("p", "panel-kicker", slot === "a" ? "Selected setting" : "Compared setting");
    target.append(kicker, h, el("p", "panel-role", `${c.role}. ${c.sample}.`));
    if (c.verdict) {
      const v = el("p", "verdict");
      if (c.verdict.mark) v.append(el("span", "judgement", c.verdict.mark), " ");
      v.append(`Sealed rule: "${c.verdict.text}" at ${c.verdict.seeds}`, " ", el("span", "cite", `(${c.verdict.claim})`));
      target.append(v);
    }
    const dl = el("dl", "pair-list measures");
    measureList(dl, c);
    const ol = el("ol", "gloss gloss-compact");
    ol.dataset.claims = c.claims.join(" ");
    for (const side of c.beside) {
      const box = el("div", "beside");
      const sideList = el("ol", "gloss gloss-compact");
      sideList.dataset.claims = side.claim;
      box.append(el("h4", undefined, side.heading), sideList);
      target.append(box);
    }
    const more = el("details", "panel-claims");
    more.append(el("summary", undefined, `Claim sentences and evidence files: ${c.claims.join(", ")}`), ol);
    target.append(dl, more);
    target.querySelectorAll(".beside").forEach((box) => target.insertBefore(box, dl));
    fillGlosses(target, claims, rejected);
  }

  function choose(id: string, next?: string): void {
    selected = id;
    if (next && next !== selected) compare = next;
    if (compare === selected) compare = ids.find((i) => i !== selected)!;
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.case === selected)));
    compareSel.replaceChildren(...data.cases.filter((c) => c.id !== selected).map((c) => {
      const o = el("option", undefined, c.title);
      o.value = c.id;
      o.selected = c.id === compare;
      return o;
    }));
    panel(document.querySelector<HTMLElement>("#panel-a")!, cases.get(selected)!, "a");
    panel(document.querySelector<HTMLElement>("#panel-b")!, cases.get(compare)!, "b");
    chart.highlight(selected, compare);
    writePrefs(PREFS_KEY, { selected, compare });
  }

  compareSel.onchange = () => choose(selected, compareSel.value);
  document.querySelector<HTMLElement>("#open-saved")!.onclick = () => choose(ids[0]);

  const chart = drawChart(data);
  choose(selected, compare);

  document.querySelector<HTMLElement>("#export")!.onclick = () => {
    const picked = [cases.get(selected)!, cases.get(compare)!];
    const claimIds = [...new Set(picked.flatMap((c) => c.claims.concat(c.beside.map((side) => side.claim))).concat(data.margin.claim))].sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
    const name = `evidence-${selected}-vs-${compare}.json`;
    downloadJson(name, {
      settings: picked.map((c) => ({ id: c.id, title: c.title, measures: c.measures, interval: c.interval, verdict: c.verdict })),
      margin: data.margin,
      checker: "python3 website/tools/check_export.py <this file>",
    }, data, claimIds);
    document.querySelector("#export-status")!.textContent = `Saved ${name}, claims ${claimIds.join(" ")}`;
  };
}

interface Chart { highlight(a: string, b: string): void; }

// The verdict chart: one row per 410M scoring setting, point and 95% interval against the sealed margin.
function drawChart(data: StudyData): Chart {
  const svg = document.querySelector<SVGSVGElement>("#chart")!;
  [...svg.children].forEach((n) => { if (n.tagName !== "title" && n.tagName !== "desc") n.remove(); });
  const rows = data.cases.filter((c) => c.interval);
  const order = ["410m-nobos", "410m-bos"].filter((id) => rows.some((r) => r.id === id));
  const m = data.margin.value;
  const x0 = 40, x1 = 690, lo = -0.06, hi = 0.06;
  const x = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  const rowY = (k: number) => 52 + k * 72;
  const axisY = rowY(order.length - 1) + 36;
  svg.setAttribute("viewBox", `0 0 720 ${axisY + 32}`);
  // Each row's label and value sit in a strip above its own stretch of the band, so no band edge or zero line runs through text.
  const band = svgEl("g", { class: "band-layer" });
  order.forEach((_, k) => {
    const top = rowY(k) - 16;
    const bottom = k === order.length - 1 ? axisY : rowY(k) + 16;
    band.append(svgEl("rect", { class: "margin-band", x: x(-m), y: top, width: x(m) - x(-m), height: bottom - top }));
    for (const edge of [-m, m]) band.append(svgEl("line", { class: "margin-edge", x1: x(edge), x2: x(edge), y1: top, y2: bottom }));
    band.append(svgEl("line", { class: "zero", x1: x(0), x2: x(0), y1: top, y2: bottom }));
  });
  band.append(svgEl("text", { class: "chart-note", x: x(m) + 6, y: axisY - 8 }, `margin ${m.toFixed(2)}`));
  svg.append(band);
  svg.append(svgEl("line", { class: "axis", x1: x0, x2: x1, y1: axisY, y2: axisY }));
  for (const t of [-m, -m / 2, 0, m / 2, m]) {
    svg.append(svgEl("line", { class: "tick", x1: x(t), x2: x(t), y1: axisY, y2: axisY + 6 }));
    svg.append(svgEl("text", { class: "tick-label", x: x(t), y: axisY + 22, "text-anchor": "middle" }, t === 0 ? "0" : `${t < 0 ? "-" : "+"}${Math.abs(t).toFixed(2)}`));
  }
  const groups = new Map<string, SVGElement>();
  const descParts: string[] = [];
  order.forEach((id, k) => {
    const c = rows.find((r) => r.id === id)!;
    const iv = c.interval!;
    const y = rowY(k);
    const g = svgEl("g", { class: "row", "data-case": id, "data-k": k + 1 });
    const short = c.title.replace("Pythia 410M, ", "");
    const label = `${c.verdict?.mark ? "* " : ""}${short[0].toUpperCase()}${short.slice(1)}: ${(c.verdict?.text ?? "").split(":")[0]}`;
    g.append(svgEl("text", { class: "row-label", x: x0, y: y - 26 }, label));
    g.append(svgEl("text", { class: "row-value", x: x1, y: y - 26, "text-anchor": "end" }, `+${iv.diff.toFixed(3)} (${iv.lo.toFixed(3)} to ${iv.hi.toFixed(3)})`));
    g.append(svgEl("line", { class: "interval", x1: x(iv.lo), x2: x(iv.hi), y1: y, y2: y }));
    g.append(svgEl("line", { class: "cap", x1: x(iv.lo), x2: x(iv.lo), y1: y - 7, y2: y + 7 }));
    g.append(svgEl("line", { class: "cap", x1: x(iv.hi), x2: x(iv.hi), y1: y - 7, y2: y + 7 }));
    g.append(svgEl("circle", { class: "point", cx: x(iv.diff), cy: y, r: 6 }));
    svg.append(g);
    groups.set(id, g);
    descParts.push(`${c.title}: +${iv.diff.toFixed(3)}, 95% interval ${iv.lo.toFixed(3)} to ${iv.hi.toFixed(3)}, sealed rule "${c.verdict?.text}".`);
  });
  svg.querySelector("desc")!.textContent = `Margin plus or minus ${m.toFixed(2)}. ${descParts.join(" ")}`;

  const stepText = [
    `The sealed margin: an interval that stays within ${m.toFixed(2)} of zero on both sides counts as a within-pair tie.`,
    ...order.map((id) => {
      const c = rows.find((r) => r.id === id)!;
      const iv = c.interval!;
      const where = iv.lo > 0 && iv.hi > m ? "is above zero and extends beyond the upper margin" : "stays inside the margin";
      return `${c.title}: +${iv.diff.toFixed(3)} (95% interval ${iv.lo.toFixed(3)} to ${iv.hi.toFixed(3)}) ${where}, so the rule returns "${c.verdict?.text}".`;
    }),
  ];
  const steps = document.querySelector<HTMLOListElement>("#steps")!;
  steps.replaceChildren(...stepText.map((t) => el("li", undefined, t)));
  document.querySelector("#slice-note")?.remove();
  const note = el("div", "beside");
  note.id = "slice-note";
  const slice = data.claims.find((c) => c.id === "C12");
  if (slice) {
    const list = el("ol", "gloss gloss-compact");
    list.append(glossItem(slice, false));
    note.append(el("h4", undefined, "How the primary setting was chosen: Pythia 14M, 124-pair development slice"), list);
  }
  steps.after(note);

  const stateText = document.querySelector<HTMLElement>("#playstate")!;
  const show = (i: number) => {
    svg.dataset.step = String(i);
    [...steps.children].forEach((li, k) => li.classList.toggle("current", k === i));
  };
  const playback = new Playback(stepText.length, 1600, show, (s) => { stateText.textContent = s; });
  const controls = document.querySelector<HTMLElement>("#playback")!;
  const syncMotion = () => { controls.hidden = reducedMotion.matches; if (reducedMotion.matches) show(stepText.length - 1); };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  svg.dataset.step = String(stepText.length - 1);
  document.querySelector<HTMLElement>("#play")!.onclick = () => { if (svg.dataset.step === String(stepText.length - 1)) playback.jump(0); playback.play(); };
  document.querySelector<HTMLElement>("#pause")!.onclick = () => playback.pause();
  document.querySelector<HTMLElement>("#reset")!.onclick = () => playback.reset();

  return {
    highlight(a: string, b: string) {
      groups.forEach((g, id) => g.setAttribute("class", `row${id === a ? " is-selected" : id === b ? " is-compared" : ""}`));
    },
  };
}

function settle<T>(p: Promise<T>, ms: number): Promise<unknown> {
  return Promise.race([p, new Promise((r) => setTimeout(r, ms))]);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    // Load the faces the hidden sections use before revealing them, so swapping fonts cannot shift the page.
    await settle(Promise.all(['400 1rem "Charis SIL"', '400 1rem "Source Sans 3"', '600 1rem "Source Sans 3"'].map((f) => document.fonts.load(f))), 1500);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = `Saved results loaded: package ${data.package_version}, data sha256 ${data.data_sha256.slice(0, 12)}`;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
