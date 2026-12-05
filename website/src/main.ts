import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Row {
  seed: number;
  fql_mse: number;
  rebrac_mse: number;
  log_ratio: number;
  fql_distill_mse: number;
  fql_success: number;
  rebrac_success: number;
  fql_result: string;
  rebrac_result: string;
  show: { fql_mse: string; rebrac_mse: string; ratio: string; log_ratio: string; fql_distill_mse: string };
}
type Data = StudyData & { rows: Row[]; decision: string; threshold: number; distill_threshold: number; episodes: number };

const PREF_KEY = "study-103-pair";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function rail(rows: Row[], selected: number): string {
  const lo = 0.12, hi = 0.22, w = 100;
  const x = (v: number) => ((v - lo) / (hi - lo)) * w;
  return rows.map((r) => {
    const a = x(r.rebrac_mse), b = x(r.fql_mse);
    return `<li class="rail-row${r.seed === selected ? " is-selected" : ""}" data-seed="${r.seed}">
      <span class="rail-seed mono">Seed ${r.seed}</span>
      <span class="rail" aria-hidden="true">
        <span class="rail-gap" style="left:${a}%;width:${b - a}%"></span>
        <span class="peg peg-rebrac" style="left:${a}%"></span>
        <span class="peg peg-fql" style="left:${b}%"></span>
      </span>
      <span class="rail-values mono">${r.show.fql_mse} vs ${r.show.rebrac_mse}</span>
    </li>`;
  }).join("");
}

function evidence(r: Row, d: Data, label: string): string {
  return `<div class="card">
    <h4>${esc(label)}: seed pair ${r.seed}</h4>
    <dl class="pair-list">
      <dt>FQL action MSE</dt><dd class="mono">${r.show.fql_mse}</dd>
      <dt>ReBRAC action MSE</dt><dd class="mono">${r.show.rebrac_mse}</dd>
      <dt>FQL over ReBRAC</dt><dd class="mono">${r.show.ratio} times</dd>
      <dt>L against the cut -0.223</dt><dd class="mono">${r.show.log_ratio}, ${r.log_ratio < d.threshold ? "below: ReBRAC closer" : "not below"}</dd>
      <dt>FQL distillation term</dt><dd class="mono">${r.show.fql_distill_mse}, below 0.9036</dd>
      <dt>Task success</dt><dd class="mono">FQL ${Math.round(r.fql_success * d.episodes)} of ${d.episodes}, ReBRAC ${Math.round(r.rebrac_success * d.episodes)} of ${d.episodes}</dd>
      <dt>Saved results</dt><dd class="mono path">${esc(r.fql_result)}<br>${esc(r.rebrac_result)}</dd>
    </dl>
  </div>`;
}

function render(data: StudyData): void {
  const d = data as Data;
  const seeds = d.rows.map((r) => r.seed);
  const saved = readPrefs(PREF_KEY, { seed: 1, compare: 0 });
  let seed = seeds.includes(Number(saved.seed)) ? Number(saved.seed) : 1;
  let compare = seeds.includes(Number(saved.compare)) && Number(saved.compare) !== seed ? Number(saved.compare) : 0;

  app.innerHTML = `
    <div class="inspector">
      <div class="controls">
        <fieldset class="seeds">
          <legend>Seed pair</legend>
          ${seeds.map((s) => `<label class="seed"><input type="radio" name="seed" value="${s}" data-seed-btn="${s}"><span>Seed ${s}</span></label>`).join("")}
        </fieldset>
        <label class="compare">Compare with
          <select id="compare">
            <option value="0">No second pair</option>
            ${seeds.map((s) => `<option value="${s}">Seed pair ${s}</option>`).join("")}
          </select>
        </label>
        <div class="play">
          <button id="play" type="button" class="quiet">Step through seeds</button>
          <span id="playstate" class="muted">stopped</span>
        </div>
      </div>
      <figure class="chart">
        <figcaption>
          <h3 id="chart-h">Distance to the dataset action at 2,000 steps, seeds 1 to 5</h3>
          <p class="legend"><span class="legend-item"><span class="key key-fql" aria-hidden="true"></span>FQL (hollow)</span> <span class="legend-item"><span class="key key-rebrac" aria-hidden="true"></span>ReBRAC control (filled)</span> <span>Further right is further from the data.</span></p>
        </figcaption>
        <ol id="rail" class="rail-list" aria-labelledby="chart-h"></ol>
      </figure>
      <div id="evidence" class="evidence stack-grid" aria-live="polite"></div>
      <div class="export">
        <button id="export" type="button" class="primary">Export pair record</button>
        <p class="muted">A JSON file with the selected pairs, their saved-result paths, the data hash and claim ids C1, C2, C6, C12 and C13.</p>
      </div>
    </div>`;

  const railEl = app.querySelector<HTMLElement>("#rail")!;
  const evidenceEl = app.querySelector<HTMLElement>("#evidence")!;
  const compareEl = app.querySelector<HTMLSelectElement>("#compare")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;

  const update = () => {
    const row = d.rows.find((r) => r.seed === seed)!;
    const other = d.rows.find((r) => r.seed === compare);
    railEl.innerHTML = rail(d.rows, seed);
    railEl.setAttribute("aria-label", d.rows.map((r) => `Seed ${r.seed}: FQL ${r.show.fql_mse}, ReBRAC ${r.show.rebrac_mse}`).join("; "));
    evidenceEl.innerHTML = evidence(row, d, "Selected") + (other ? evidence(other, d, "Compared") : "");
    app.querySelectorAll<HTMLInputElement>("input[name=seed]").forEach((i) => { i.checked = Number(i.value) === seed; });
    compareEl.value = String(compare);
    writePrefs(PREF_KEY, { seed, compare });
  };

  app.querySelectorAll<HTMLInputElement>("input[name=seed]").forEach((i) => i.addEventListener("change", () => {
    seed = Number(i.value);
    if (compare === seed) compare = 0;
    update();
  }));
  compareEl.addEventListener("change", () => { compare = Number(compareEl.value) === seed ? 0 : Number(compareEl.value); update(); });

  let playing = false;
  const playback = new Playback(seeds.length, 900, (i) => { seed = seeds[i]; if (compare === seed) compare = 0; update(); }, (s) => {
    playing = s === "playing";
    playState.textContent = s === "playing" ? "playing" : s === "paused" ? "paused" : "stopped";
    playBtn.textContent = s === "playing" ? "Pause" : "Step through seeds";
  });
  playBtn.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    playback.reset();
    playback.play();
  });
  const syncMotion = () => { playBtn.parentElement!.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  app.querySelector("#export")!.addEventListener("click", () => {
    const pick = [seed, ...(compare ? [compare] : [])].map((s) => d.rows.find((r) => r.seed === s)!);
    downloadJson(`pair-record-seed-${pick.map((r) => r.seed).join("-")}.json`, {
      setting: { task: "puzzle-3x3-play-singletask-task4-v0", steps: 2000 },
      decision: d.decision,
      threshold: d.threshold,
      pairs: pick.map((r) => ({ seed: r.seed, fql_mse: r.fql_mse, rebrac_mse: r.rebrac_mse, log_ratio: r.log_ratio, fql_distill_mse: r.fql_distill_mse, fql_result: r.fql_result, rebrac_result: r.rebrac_result })),
    }, d, ["C1", "C2", "C6", "C12", "C13"]);
  });

  update();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray((data as Data).rows)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
