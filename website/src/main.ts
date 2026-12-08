import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  seed: number; descendant: boolean; intervened: number; evidence: number;
  p_swip?: number; p_tn?: number; p_tn_cf_evidence?: number; disagree?: boolean; mechanism_match?: boolean; excluded?: string;
}
interface Structure { root: number; goal: number; edges: [number, number][] }
interface Data extends StudyData { cases: Case[]; structures: Record<string, Structure>; tree_nodes: number; extra_nodes: number; saved_example_seed: number; rows_sha256: string }
type Reader = "tn" | "swip";
interface Prefs { descendant: boolean; reader: Reader }

const PREFS_KEY = "swip-twin-viewer";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const footer = document.querySelector<HTMLElement>("footer")!;
const SVG = "http://www.w3.org/2000/svg";

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const fmt = (p: number) => p.toFixed(4);

function claim(data: Data, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="claim" data-claim="${id}">${esc(c.text)} <span class="cid">${id}</span></p>`;
}

function descendantsOf(s: Structure, node: number): Set<number> {
  const out = new Set<number>();
  const stack = [node];
  while (stack.length) {
    const x = stack.pop()!;
    for (const [a, b] of s.edges) if (a === x && !out.has(b)) { out.add(b); stack.push(b); }
  }
  return out;
}

function layout(s: Structure, n: number): Map<number, { x: number; y: number }> {
  const children = new Map<number, number[]>();
  for (const [a, b] of s.edges) if (a < n && b < n) children.set(a, [...(children.get(a) ?? []), b]);
  const pos = new Map<number, { x: number; y: number }>();
  let leaf = 0;
  let maxDepth = 0;
  const place = (v: number, d: number): number => {
    maxDepth = Math.max(maxDepth, d);
    const kids = (children.get(v) ?? []).sort((a, b) => a - b);
    const x = kids.length ? kids.map((k) => place(k, d + 1)).reduce((a, b) => a + b, 0) / kids.length : leaf++;
    pos.set(v, { x, y: d });
    return x;
  };
  place(s.root, 0);
  const extras = [...new Set(s.edges.map((e) => e[1]).filter((v) => v >= n && v !== s.goal))].sort((a, b) => a - b);
  const span = Math.max(leaf - 1, 1);
  extras.forEach((v, i) => pos.set(v, { x: (span * (i + 1)) / (extras.length + 1), y: maxDepth + 1 }));
  pos.set(s.goal, { x: span / 2, y: maxDepth + 2 });
  const sx = 200 / span;
  for (const [v, p] of pos) pos.set(v, { x: 20 + p.x * sx, y: 22 + p.y * 46 });
  return pos;
}

function el(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}

function drawWorld(g: SVGElement, s: Structure, c: Case, n: number, intervened: boolean, ringHere: boolean): void {
  const pos = layout(s, n);
  const below = intervened ? descendantsOf(s, c.intervened) : new Set<number>();
  for (const [a, b] of s.edges) {
    const pa = pos.get(a)!, pb = pos.get(b)!;
    const cut = intervened && b === c.intervened;
    g.append(el("line", { x1: pa.x, y1: pa.y, x2: pb.x, y2: pb.y, class: cut ? "edge cut" : below.has(b) ? "edge below" : "edge" }));
  }
  for (const [v, p] of pos) {
    const cls = ["node"];
    if (below.has(v)) cls.push("below");
    if (intervened && v === c.intervened) cls.push("do");
    if (v === s.goal) cls.push("goal");
    g.append(el("circle", { cx: p.x, cy: p.y, r: 9, class: cls.join(" ") }));
    const label = v === s.goal ? "g" : v >= n ? `e${v - n + 1}` : String(v);
    g.append(el("text", { x: p.x, y: p.y + 3.5, class: "nlabel" }, label));
    if (ringHere && v === c.evidence) g.append(el("circle", { cx: p.x, cy: p.y, r: 14, class: "ring" }));
  }
}

function pairedTrees(data: Data, c: Case, reader: Reader | "both", caption: string): HTMLElement {
  const s = data.structures[String(c.seed)];
  const fig = document.createElement("figure");
  fig.className = "trees";
  const height = Math.max(...[...layout(s, data.tree_nodes).values()].map((q) => q.y)) + 22;
  const svg = el("svg", { viewBox: `0 0 500 ${height}`, role: "img", "aria-labelledby": `cap-${c.seed}-${reader}` }) as SVGSVGElement;
  const left = el("g", {});
  const right = el("g", { transform: "translate(260 0)" });
  drawWorld(left, s, c, data.tree_nodes, false, reader !== "swip");
  drawWorld(right, s, c, data.tree_nodes, true, reader !== "tn");
  svg.append(left, el("line", { x1: 250, y1: 6, x2: 250, y2: height - 6, class: "divider" }), right);
  const worlds = document.createElement("p");
  worlds.className = "worlds";
  worlds.textContent = `Left: factual world. Right: intervened world, do(r(${c.intervened}) = false).`;
  fig.append(svg, worlds);
  const cap = document.createElement("figcaption");
  cap.id = `cap-${c.seed}-${reader}`;
  cap.textContent = caption;
  fig.append(cap);
  return fig;
}

function legend(): string {
  return `<ul class="legend" aria-label="Drawing key">
    <li><span class="key ring-key" aria-hidden="true"></span>evidence r(v) = false, ringed in the world it is read in</li>
    <li><span class="key do-key" aria-hidden="true"></span>intervened node, its incoming edges cut</li>
    <li><span class="key below-key" aria-hidden="true"></span>below the intervened node: can differ between the worlds</li>
    <li><span class="key goal-key" aria-hidden="true"></span>g, the goal node queried in the intervened world; e1 and e2 are the extra nodes</li>
  </ul>`;
}

function chart(data: Data, selected: Case | undefined): string {
  const max = 0.1746;
  const w = 600, x0 = 90, x1 = 580;
  const strata: [boolean, string][] = [[true, "below"], [false, "not below"]];
  let marks = "";
  strata.forEach(([desc, label], i) => {
    const y = 40 + i * 70;
    marks += `<text x="${x0 - 10}" y="${y + 4}" class="clabel" text-anchor="end">${label}</text><line x1="${x0}" x2="${x1}" y1="${y}" y2="${y}" class="track"/>`;
    data.cases.filter((c) => c.descendant === desc && c.excluded === undefined).forEach((c, j) => {
      const d = Math.abs(c.p_swip! - c.p_tn!);
      const x = x0 + (d / max) * (x1 - x0);
      const jitter = ((j % 5) - 2) * 4;
      const on = selected && selected.seed === c.seed && selected.descendant === desc;
      marks += `<circle cx="${x.toFixed(1)}" cy="${y + jitter}" r="${on ? 6 : 3.5}" class="${on ? "dot on" : "dot"}"><title>seed ${c.seed}: ${fmt(d)}</title></circle>`;
    });
  });
  marks += `<line x1="${x0}" x2="${x1}" y1="150" y2="150" class="axis"/><text x="${x0}" y="168" class="tick">0</text><text x="${x1}" y="168" class="tick" text-anchor="end">0.1746</text><text x="${(x0 + x1) / 2}" y="190" class="tick" text-anchor="middle">|P_SWIP minus P_TN| per query</text>`;
  return `<div class="scroll-region" role="region" aria-label="Chart of the difference per query" tabindex="0"><svg viewBox="0 0 ${w} 200" class="chart" role="img" aria-labelledby="chart-cap">${marks}</svg></div>`;
}

function render(data: Data): void {
  const evaluated = (desc: boolean) => data.cases.filter((c) => c.descendant === desc && c.excluded === undefined);
  const saved = data.cases.find((c) => c.seed === data.saved_example_seed && !c.descendant && c.excluded === undefined) ?? evaluated(false)[0];
  const prefs = readPrefs<Prefs>(PREFS_KEY, { descendant: true, reader: "tn" });
  if (typeof prefs.descendant !== "boolean") prefs.descendant = true;
  if (prefs.reader !== "tn" && prefs.reader !== "swip") prefs.reader = "tn";
  let current = evaluated(prefs.descendant)[0];

  document.querySelector("#hero-claims")!.innerHTML = `
      <h2 class="h-small">The paper's width ordering, Fig. 5 development slice</h2>
      ${claim(data, "C10")}
      <h2 class="h-small">Control: evidence not below the intervened node</h2>
      ${claim(data, "C2")}
      <p><a class="action" href="#viewer">Inspect a saved query</a></p>`;
  app.innerHTML = `

  <section aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: what it set out to do</h2>
    <p>A counterfactual query asks: given what we saw, what would have happened had we forced an atom to a value? The twin network of Kiesel et al. 2023 answers it with two copies of the program that share every random choice: the evidence is read in the factual copy, the intervention and the query sit in the counterfactual copy. SWIP removes the rules of the intervened atom, replaces its uses with a fixed value and evaluates evidence and query in that one program. The paper's experiments report treewidth and compile time on random reachability programs, not query probabilities.</p>
    <h3>What we reproduced: the width ordering on a development slice</h3>
    ${claim(data, "C10")}
    <h3>Why we rebuilt the benchmark instead of running the upstream code</h3>
    ${claim(data, "C12")}
    ${claim(data, "C11")}
  </section>

  <section aria-labelledby="study-h">
    <h2 id="study-h">Our study: where the evidence is read</h2>
    <p>We asked both methods for the probability that the goal is reached under do(r(v') = false), given the evidence r(v) = false, on 48 programs. Each program gives one query where v sits below v' and one where it does not.</p>
    ${claim(data, "C13")}
    <h3>Evidence not below the intervened node (non-descendant stratum)</h3>
    ${claim(data, "C2")}
    <h3>Evidence below the intervened node (descendant stratum)</h3>
    ${claim(data, "C1")}
    ${claim(data, "C4")}
    <h3>Both strata: SWIP against a twin network with the evidence moved</h3>
    ${claim(data, "C3")}
  </section>

  <section aria-labelledby="viewer-h" id="viewer">
    <h2 id="viewer-h">Inspect one saved query</h2>
    <p>Pick a query from the run, choose which method's reading of the evidence to draw, compare the two answers, and download the case. The values are the saved rows of the run, checked by the validator.</p>
    <div class="controls">
      <fieldset>
        <legend>Stratum</legend>
        <label><input type="radio" name="stratum" value="d"> Evidence below the intervened node</label>
        <label><input type="radio" name="stratum" value="n"> Evidence not below</label>
      </fieldset>
      <label class="select">Query (program seed)
        <select id="case"></select>
      </label>
      <fieldset>
        <legend>Draw the evidence as read by</legend>
        <label><input type="radio" name="reader" value="tn"> Twin network: factual world</label>
        <label><input type="radio" name="reader" value="swip"> SWIP: intervened world</label>
      </fieldset>
    </div>
    <div class="viewer-body">
      <div id="viewer-figure"></div>
      <div class="readout">
        <dl class="pair-list" id="values"></dl>
        <p id="verdict" class="verdict" aria-live="polite"></p>
        <div class="buttons">
          <button type="button" id="play">Step through this stratum</button>
          <button type="button" id="pause" hidden>Pause</button>
          <span id="playstate" class="muted">paused</span>
          <button type="button" id="export">Download this case</button>
        </div>
        <p class="muted small">The download carries the data hash and claim ids; website/tools/check_export.py accepts it only if every value matches the saved row.</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="chart-h">
    <h2 id="chart-h">Measured difference per query, both strata</h2>
    <div id="chart"></div>
    <p id="chart-cap" class="muted">Each dot is one evaluated query. Top row: evidence below the intervened node (descendant stratum); bottom row: evidence not below it. The larger green dot is the query open in the viewer. ${esc(data.claims.find((c) => c.id === "C4")!.text)}</p>
  </section>

  <section aria-labelledby="more-h">
    <h2 id="more-h">Methods, checks, limits and sources</h2>
    <details><summary>Checks on this run</summary>${claim(data, "C6")}${claim(data, "C7")}${claim(data, "C8")}${claim(data, "C9")}${claim(data, "C5")}</details>
    <details><summary>Methods</summary><p>Exact inference with ProbLog and the SDD backend on three programs per query: SWIP, the twin network with the evidence in the factual copy, and the twin network with the evidence in the counterfactual copy. Every probabilistic choice is a named fact, so both copies share noise exactly. Two answers count as different when they differ by more than 1e-9. The generator, SWIP and the twin network are our reimplementation from the paper's text and the upstream code.</p></details>
    <details><summary>Limits and what was not run</summary>${claim(data, "C14")}<p>The disagreement rate depends on how often a descendant evidence atom changes value, so it is specific to this generator and size. We read part of the paper at quick depth and did not check whether the correctness theorem's assumptions exclude evidence below the intervened atom.</p></details>
    <details><summary>Sources and licenses</summary><ul>
      <li>Paper: Habib, Belle, He, "Efficient Counterfactual Reasoning in ProbLog via Single World Intervention Programs", <a href="https://arxiv.org/abs/2603.20505">arXiv 2603.20505v1</a>.</li>
      <li>Upstream code read, not copied: <a href="https://github.com/EVIEHub/swip">github.com/EVIEHub/swip</a> at commit 8d4b799, MIT license.</li>
      <li>Reference method: the twin network of Kiesel et al. 2023.</li>
      <li>Design review list: unslop by Damir Sokolovsky, CC BY 4.0.</li>
    </ul></details>
  </section>`;

  document.querySelector("#saved")!.replaceChildren(pairedTrees(data, saved, "both",
    `Saved example, seed ${saved.seed}: evidence r(${saved.evidence}) is not below the intervened node ${saved.intervened}, so it has the same value in both worlds. Twin network ${fmt(saved.p_tn!)}, SWIP ${fmt(saved.p_swip!)}.`));
  const legendHost = document.createElement("div");
  legendHost.innerHTML = legend();
  document.querySelector("#saved")!.append(legendHost.firstElementChild!);

  const select = document.querySelector<HTMLSelectElement>("#case")!;
  const fig = document.querySelector<HTMLElement>("#viewer-figure")!;
  const values = document.querySelector<HTMLElement>("#values")!;
  const verdict = document.querySelector<HTMLElement>("#verdict")!;
  const chartHost = document.querySelector<HTMLElement>("#chart")!;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  if (reducedMotion.matches) { playBtn.hidden = true; playState.hidden = true; }

  const fillSelect = () => {
    const list = evaluated(prefs.descendant);
    select.innerHTML = list.map((c) => `<option value="${c.seed}">seed ${c.seed}: v' = ${c.intervened}, v = ${c.evidence}</option>`).join("");
    if (!list.includes(current)) current = list[0];
    select.value = String(current.seed);
  };
  const show = () => {
    const c = current;
    const d = Math.abs(c.p_swip! - c.p_tn!);
    fig.replaceChildren(pairedTrees(data, c, prefs.reader,
      `Seed ${c.seed}: intervened node ${c.intervened}, evidence node ${c.evidence}, ${c.descendant ? "below" : "not below"} the intervened node. Ringed: where ${prefs.reader === "tn" ? "the twin network" : "SWIP"} reads the evidence.`));
    values.innerHTML = `
      <dt>Twin network, evidence in the factual world</dt><dd class="num ${prefs.reader === "tn" ? "lead" : ""}">${fmt(c.p_tn!)}</dd>
      <dt>SWIP, evidence in the intervened world</dt><dd class="num ${prefs.reader === "swip" ? "lead" : ""}">${fmt(c.p_swip!)}</dd>
      <dt>Twin network with the evidence moved to the intervened world</dt><dd class="num">${fmt(c.p_tn_cf_evidence!)}</dd>
      <dt>|SWIP minus twin network|</dt><dd class="num">${fmt(d)}</dd>`;
    verdict.textContent = c.disagree
      ? `The two answers differ (by more than 1e-9) for seed ${c.seed}. SWIP ${c.mechanism_match ? "equals" : "does not equal"} the twin network with the evidence moved.`
      : `The two answers agree to 1e-9 for seed ${c.seed}.`;
    chartHost.innerHTML = chart(data, c);
  };
  const sync = () => {
    document.querySelectorAll<HTMLInputElement>("input[name=stratum]").forEach((r) => { r.checked = (r.value === "d") === prefs.descendant; });
    document.querySelectorAll<HTMLInputElement>("input[name=reader]").forEach((r) => { r.checked = r.value === prefs.reader; });
  };

  let playback = new Playback(evaluated(prefs.descendant).length, 900, () => {}, () => {});
  const makePlayback = () => {
    const list = evaluated(prefs.descendant);
    playback = new Playback(list.length, 900, (i) => { current = list[i]; select.value = String(current.seed); show(); }, (s) => {
      playState.textContent = s;
      playBtn.hidden = s === "playing" || reducedMotion.matches;
      pauseBtn.hidden = s !== "playing";
    });
  };
  makePlayback();

  document.querySelectorAll<HTMLInputElement>("input[name=stratum]").forEach((r) => r.addEventListener("change", () => {
    playback.pause();
    prefs.descendant = r.value === "d";
    writePrefs(PREFS_KEY, prefs);
    fillSelect(); makePlayback(); show();
  }));
  document.querySelectorAll<HTMLInputElement>("input[name=reader]").forEach((r) => r.addEventListener("change", () => {
    prefs.reader = r.value as Reader;
    writePrefs(PREFS_KEY, prefs);
    show();
  }));
  select.addEventListener("change", () => {
    playback.pause();
    current = evaluated(prefs.descendant).find((c) => String(c.seed) === select.value)!;
    show();
  });
  playBtn.addEventListener("click", () => {
    const list = evaluated(prefs.descendant);
    const at = list.indexOf(current);
    if (at >= list.length - 1) playback.jump(0); else playback.jump(at);
    playback.play();
  });
  pauseBtn.addEventListener("click", () => playback.pause());
  document.querySelector("#export")!.addEventListener("click", () => {
    const c = current;
    const claimIds = c.descendant ? ["C1", "C3", "C4", "C13"] : ["C2", "C3", "C4"];
    downloadJson(`swip-twin-case-seed-${c.seed}-${c.descendant ? "descendant" : "non-descendant"}.json`, {
      case: { seed: c.seed, descendant: c.descendant, intervened: c.intervened, evidence: c.evidence, p_swip: c.p_swip, p_tn: c.p_tn,
        p_tn_cf_evidence: c.p_tn_cf_evidence, disagree: c.disagree, mechanism_match: c.mechanism_match, abs_difference: Math.abs(c.p_swip! - c.p_tn!) },
      rows_sha256: data.rows_sha256,
      reader_drawn: prefs.reader,
    }, data, claimIds);
  });

  sync(); fillSelect(); show();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || !data.structures) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    footer.hidden = false;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    footer.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
