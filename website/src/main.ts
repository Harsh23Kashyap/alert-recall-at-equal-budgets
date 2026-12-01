import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";
import { traceSvg, toDay, isoDay, type Alert } from "./draw";

type Verdict = "both" | "cenalert" | "control" | "neither";
type Filter = "all" | Verdict;
interface Country {
  code: string; window: number; z: number; zero_share: number; sparse: boolean; days_scored: number; events: number;
  cenalert_alerts: number; control_alerts: number; cenalert_hits: number; control_hits: number; cenalert_hits_1day: number; control_hits_1day: number;
}
interface Ev {
  id: string; country: string; start: string; end: string; source: string; cause: string; services: string; regions: string; links: string[];
  cenalert_hit: boolean; control_hit: boolean; verdict: Verdict; in_window: Alert[]; excerpt_first: string; excerpt: number[]; excerpt_alerts: Alert[];
}
interface Desk extends StudyData { window_days: number; excerpt_days: number; saved_example: string; artifact_commit: string; countries: Country[]; events: Ev[] }
interface Prefs { country: string; event: string; compare: string; filter: Filter }

const PREFS_KEY = "study-010-desk";
const EXPORT_CLAIMS = ["C1", "C3", "C16", "C17"];
const VERDICT: Record<Verdict, string> = {
  both: "Found by both detectors", cenalert: "Found only by CenAlert", control: "Found only by the plain Z-score", neither: "Found by neither detector",
};
const FILTERS: [Filter, string][] = [["all", "All"], ["both", "Both"], ["cenalert", "CenAlert only"], ["control", "Plain Z-score only"], ["neither", "Neither"]];

const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");
const exampleBody = $("#example-body");

let regionNames: Intl.DisplayNames | null = null;
try { regionNames = new Intl.DisplayNames(["en"], { type: "region" }); } catch { regionNames = null; }
const nameCache = new Map<string, string>();
const countryName = (cc: string): string => {
  let name = nameCache.get(cc);
  if (name === undefined) {
    try { name = regionNames?.of(cc) ?? cc; } catch { name = cc; }
    nameCache.set(cc, name);
  }
  return name;
};
const nextTask = () => new Promise<void>((resolve) => setTimeout(resolve, 0));

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function offsetText(days: number): string {
  if (days === 0) return "same day";
  const n = Math.abs(days);
  return `${n} day${n === 1 ? "" : "s"} ${days < 0 ? "before" : "after"}`;
}

function uniqueList(field: string): string {
  const seen = new Set<string>();
  const out: string[] = [];
  for (const part of field.split(",").map((s) => s.trim()).filter(Boolean)) {
    const key = part.toLowerCase();
    if (!seen.has(key)) { seen.add(key); out.push(part); }
  }
  return out.join(", ");
}

function windowText(ev: Ev, w: number): string {
  const e = toDay(ev.start);
  return `${isoDay(e - w)} to ${isoDay(e + w)}`;
}

function traceLabel(ev: Ev, w: number): string {
  const starts = ev.excerpt_alerts.map((a) => a.start);
  const last = isoDay(toDay(ev.excerpt_first) + ev.excerpt.length - 1);
  return `Daily search interest in the Virtual Private Network topic in ${countryName(ev.country)}, ${ev.excerpt_first} to ${last}. ` +
    `Matching window ${windowText(ev, w)}. CenAlert alert starts in view: ${starts.length ? starts.join(", ") : "none"}.`;
}

function stampList(ev: Ev): HTMLUListElement {
  const list = el("ul", { class: "stamps" });
  const cen = el("li", { class: "stamp" });
  cen.append(el("span", { class: `mark${ev.cenalert_hit ? " hit" : ""}`, "aria-hidden": "true" }), el("span", { class: "who" }, "CenAlert"),
    el("span", {}, ev.cenalert_hit ? `alert start inside the window: ${ev.in_window.map((a) => `${a.start} (${offsetText(a.offset)})`).join(", ")}` : "no alert start inside the window"));
  const ctl = el("li", { class: "stamp" });
  ctl.append(el("span", { class: `mark control${ev.control_hit ? " hit" : ""}`, "aria-hidden": "true" }), el("span", { class: "who" }, "Plain Z-score"),
    el("span", {}, ev.control_hit ? "an alert start inside the window (its date is not recorded by the run)" : "no alert start inside the window"));
  list.append(cen, ctl);
  return list;
}

function renderExample(data: Desk, events: Map<string, Ev>): void {
  const ev = events.get(data.saved_example)!;
  exampleBody.replaceChildren();
  const title = el("p", { class: "verdict" }, `${countryName(ev.country)}, report starting `);
  title.append(el("span", { class: "nowrap" }, ev.start));
  exampleBody.append(title);
  const fig = el("div", { class: "example-figure scroll-region", role: "region", "aria-label": "Search-interest trace for the saved example", tabindex: "0" });
  fig.innerHTML = traceSvg(ev, data.window_days, 360, 190, traceLabel(ev, data.window_days), true);
  exampleBody.append(fig, stampList(ev));
  exampleBody.append(el("p", { class: "source-line" }, `Reported by ${ev.source}.`));
  const open = el("a", { href: "#desk", class: "example-link" }, "Open this event in the desk");
  open.addEventListener("click", () => { state.country = ev.country; state.event = ev.id; state.filter = "all"; refresh(); });
  const p = el("p", { class: "example-open" });
  p.append(open);
  exampleBody.append(p);
}

let data: Desk;
let byId = new Map<string, Ev>();
let byCountry = new Map<string, Ev[]>();
let countries = new Map<string, Country>();
let state: Prefs = { country: "", event: "", compare: "", filter: "all" };
let playback: Playback | null = null;
let wired = false;

function validState(p: Prefs): Prefs {
  const fallback = byId.get(data.saved_example)!;
  const country = countries.has(p.country) ? p.country : fallback.country;
  const ev = byId.get(p.event);
  const event = ev && ev.country === country ? ev.id : (country === fallback.country ? fallback.id : byCountry.get(country)![0].id);
  const compare = byId.has(p.compare) && p.compare !== event ? p.compare : "";
  const filter = FILTERS.some(([f]) => f === p.filter) ? p.filter : "all";
  return { country, event, compare, filter };
}

function visibleEvents(): Ev[] {
  const list = byCountry.get(state.country) ?? [];
  return state.filter === "all" ? list : list.filter((e) => e.verdict === state.filter);
}

function renderFilters(): void {
  const box = $("#filters");
  box.replaceChildren();
  const list = byCountry.get(state.country) ?? [];
  for (const [f, label] of FILTERS) {
    const n = f === "all" ? list.length : list.filter((e) => e.verdict === f).length;
    const b = el("button", { type: "button", "data-filter": f, "aria-pressed": String(state.filter === f) });
    b.append(document.createTextNode(label), el("span", { class: "count" }, String(n)));
    box.append(b);
  }
}

function renderList(): void {
  const ul = $("#events");
  ul.replaceChildren();
  const list = visibleEvents();
  $("#list-note").textContent = list.length ? "" : "No events in this country match the filter.";
  for (const ev of list) {
    const li = el("li");
    const b = el("button", { type: "button", "data-event": ev.id, "aria-pressed": String(ev.id === state.event) });
    b.append(el("span", { class: "date" }, ev.start), el("span", { class: "what" }, VERDICT[ev.verdict]));
    li.append(b);
    ul.append(li);
  }
}

function fact(dl: HTMLElement, term: string, value: string | Node): void {
  const dd = el("dd");
  if (typeof value === "string") dd.textContent = value; else dd.append(value);
  dl.append(el("dt", {}, term), dd);
}

function linkList(links: string[]): Node {
  if (!links.length) return document.createTextNode("none given in the list");
  const frag = document.createDocumentFragment();
  links.forEach((u, i) => {
    let host = u;
    try { host = new URL(u).hostname.replace(/^www\./, ""); } catch { host = u; }
    const a = el("a", { href: u, rel: "noopener noreferrer" }, links.length > 1 ? `${host} (${i + 1})` : host);
    frag.append(a);
    if (i < links.length - 1) frag.append(document.createTextNode(", "));
  });
  return frag;
}

function renderEvidence(): void {
  const ev = byId.get(state.event)!;
  const c = countries.get(ev.country)!;
  const w = data.window_days;
  $("#event-title").replaceChildren(`${countryName(ev.country)}, report starting `, el("span", { class: "nowrap" }, ev.start));
  const verdict = $("#verdict");
  verdict.replaceChildren(el("span", { class: ev.verdict === "neither" ? "" : "tag" }, VERDICT[ev.verdict]));
  $("#trace").innerHTML = traceSvg(ev, w, 720, 260, traceLabel(ev, w));
  const facts = $("#event-facts");
  facts.replaceChildren();
  fact(facts, "Reported by", ev.source || "not given");
  fact(facts, "Report dates", ev.end ? `${ev.start} to ${ev.end}` : `${ev.start}, no end date given`);
  fact(facts, "Cause given", ev.cause ? uniqueList(ev.cause) : "not given");
  fact(facts, "Services named", ev.services ? uniqueList(ev.services) : "not given");
  fact(facts, "Regions", ev.regions ? uniqueList(ev.regions) : "not given");
  fact(facts, "Links in the list", linkList(ev.links));
  const win = $("#window-facts");
  win.replaceChildren();
  fact(win, "Window", windowText(ev, w));
  fact(win, "CenAlert", ev.cenalert_hit ? ev.in_window.map((a) => `alert from ${a.start} to ${a.end} (start ${offsetText(a.offset)})`).join("; ") : "no alert start inside the window");
  fact(win, "Plain Z-score", ev.control_hit ? "an alert start inside the window; the run records the verdict, not the date" : "no alert start inside the window");
  $("#country-title").textContent = `${countryName(ev.country)} (${ev.country})`;
  const cf = $("#country-facts");
  cf.replaceChildren();
  fact(cf, "Series type", `${c.sparse ? "sparse" : "dense"}: zero share of scored days ${c.zero_share.toFixed(2)}`);
  fact(cf, "Tuned window and threshold", `${c.window} days, z ${c.z.toFixed(2)}`);
  fact(cf, "Alerts raised", `CenAlert ${c.cenalert_alerts}, plain Z-score ${c.control_alerts}${c.control_alerts < c.cenalert_alerts ? " (fewer qualifying runs than CenAlert's count)" : ""}`);
  fact(cf, "Reported events found", `CenAlert ${c.cenalert_hits} of ${c.events}, plain Z-score ${c.control_hits} of ${c.events}`);
}

function compareRows(ev: Ev): string[] {
  const c = countries.get(ev.country)!;
  return [
    `${countryName(ev.country)} (${ev.country})`, ev.start, ev.source || "not given", VERDICT[ev.verdict],
    ev.cenalert_hit ? ev.in_window.map((a) => `${a.start} (${offsetText(a.offset)})`).join(", ") : "none",
    ev.control_hit ? "inside, date not recorded" : "none", c.sparse ? "sparse" : "dense", `${c.cenalert_alerts} and ${c.control_alerts}`,
  ];
}

function renderCompare(): void {
  const sel = $<HTMLSelectElement>("#compare");
  sel.value = state.compare;
  const table = $("#compare-table");
  table.replaceChildren();
  const a = byId.get(state.event)!;
  const b = state.compare ? byId.get(state.compare) : undefined;
  const labels = ["Country", "Report start", "Reported by", "Verdict", "CenAlert alert start in window", "Plain Z-score in window", "Series type", "Alerts in the country (CenAlert and plain)"];
  const head = el("thead");
  const hr = el("tr");
  hr.append(el("th", { scope: "col" }, "Measure"), el("th", { scope: "col" }, "Selected event"), el("th", { scope: "col" }, b ? "Second event" : "Second event (pick one above)"));
  head.append(hr);
  const body = el("tbody");
  const ra = compareRows(a);
  const rb = b ? compareRows(b) : labels.map(() => "");
  labels.forEach((label, i) => {
    const tr = el("tr");
    tr.append(el("th", { scope: "row" }, label), el("td", {}, ra[i]), el("td", {}, rb[i]));
    body.append(tr);
  });
  table.append(head, body);
}

function fillSelects(): void {
  const csel = $<HTMLSelectElement>("#country");
  csel.replaceChildren();
  const sorted = [...countries.values()].sort((x, y) => countryName(x.code).localeCompare(countryName(y.code)));
  for (const c of sorted) csel.append(el("option", { value: c.code }, `${countryName(c.code)} (${c.code}), ${c.events} event${c.events === 1 ? "" : "s"}`));
  const cmp = $<HTMLSelectElement>("#compare");
  cmp.replaceChildren(el("option", { value: "" }, "None"));
  for (const c of sorted) {
    const group = el("optgroup", { label: countryName(c.code) });
    for (const ev of byCountry.get(c.code) ?? []) group.append(el("option", { value: ev.id }, `${ev.start}, ${VERDICT[ev.verdict].toLowerCase()}`));
    cmp.append(group);
  }
}

function setupPlayback(): void {
  playback?.pause();
  const list = visibleEvents();
  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), reset = $<HTMLButtonElement>("#reset");
  const stateText = $("#playstate");
  play.disabled = list.length < 2;
  pause.disabled = true;
  reset.disabled = true;
  stateText.textContent = list.length < 2 ? "Walk-through needs at least two events in the list" : "Walk-through not started";
  playback = new Playback(list.length, 1600, (i) => {
    const ev = list[i];
    if (!ev) return;
    state.event = ev.id;
    if (state.compare === ev.id) state.compare = "";
    save();
    renderList();
    renderEvidence();
    renderCompare();
    stateText.textContent = `Walk-through at event ${i + 1} of ${list.length}`;
  }, (s) => {
    pause.disabled = s !== "playing";
    reset.disabled = false;
    play.disabled = s === "playing";
    stateText.textContent = s === "playing" ? "Walk-through playing" : s === "paused" ? "Walk-through paused" : "Walk-through done";
  });
}

function applyMotionPreference(): void {
  const reduced = reducedMotion.matches;
  $("#walk-controls").hidden = reduced;
  $("#play").hidden = reduced;
  $("#reduced-note").hidden = !reduced;
  if (reduced) playback?.pause();
}

function save(): void { writePrefs(PREFS_KEY, state); }

function refresh(): void {
  state = validState(state);
  save();
  $<HTMLSelectElement>("#country").value = state.country;
  renderFilters();
  renderList();
  renderEvidence();
  renderCompare();
  setupPlayback();
}

function exportCase(): void {
  const caseOf = (ev: Ev) => ({
    id: ev.id, country: ev.country, event_start: ev.start, verdict: ev.verdict, cenalert_hit: ev.cenalert_hit, control_hit: ev.control_hit,
    cenalert_alert_starts_in_window: ev.in_window.map((a) => a.start),
    report: { source: ev.source, end_date: ev.end, cause: ev.cause, services: ev.services, regions: ev.regions, links: ev.links },
  });
  const a = byId.get(state.event)!;
  const b = state.compare ? byId.get(state.compare) ?? null : null;
  downloadJson(`cenalert-case-${a.id}${b ? `-vs-${b.id}` : ""}.json`,
    { kind: "cenalert-event-case-sheet", window_days: data.window_days, artifact_commit: data.artifact_commit,
      selected: caseOf(a), compared: b ? caseOf(b) : null }, data, EXPORT_CLAIMS);
}

function wire(): void {
  if (wired) return;
  wired = true;
  $<HTMLSelectElement>("#country").addEventListener("change", (e) => {
    state.country = (e.target as HTMLSelectElement).value; state.event = ""; state.filter = "all"; refresh();
  });
  $("#filters").addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button[data-filter]");
    if (!b) return;
    state.filter = b.dataset.filter as Filter;
    const list = visibleEvents();
    if (list.length && !list.some((ev) => ev.id === state.event)) state.event = list[0].id;
    save(); renderFilters(); renderList(); renderEvidence(); renderCompare(); setupPlayback();
  });
  $("#events").addEventListener("click", (e) => {
    const b = (e.target as HTMLElement).closest<HTMLButtonElement>("button[data-event]");
    if (!b) return;
    playback?.pause();
    state.event = b.dataset.event!;
    if (state.compare === state.event) state.compare = "";
    save(); renderList(); renderEvidence(); renderCompare();
    $<HTMLButtonElement>(`#events button[data-event="${state.event}"]`).focus();
  });
  $<HTMLSelectElement>("#compare").addEventListener("change", (e) => {
    const v = (e.target as HTMLSelectElement).value;
    state.compare = v === state.event ? "" : v; save(); renderCompare();
  });
  $("#play").addEventListener("click", () => playback?.play());
  $("#pause").addEventListener("click", () => playback?.pause());
  $("#reset").addEventListener("click", () => playback?.reset());
  $("#export").addEventListener("click", exportCase);
  reducedMotion.addEventListener?.("change", applyMotionPreference);
}

async function render(d: StudyData): Promise<void> {
  const desk = d as Desk;
  if (!Array.isArray(desk.events) || !Array.isArray(desk.countries) || typeof desk.window_days !== "number") throw new Error("unexpected data shape");
  data = desk;
  byId = new Map(desk.events.map((e) => [e.id, e]));
  countries = new Map(desk.countries.map((c) => [c.code, c]));
  byCountry = new Map();
  for (const ev of desk.events) {
    if (!byCountry.has(ev.country)) byCountry.set(ev.country, []);
    byCountry.get(ev.country)!.push(ev);
  }
  if (!byId.has(desk.saved_example)) throw new Error("saved example missing");
  renderExample(desk, byId);
  await nextTask();
  fillSelects();
  await nextTask();
  state = readPrefs<Prefs>(PREFS_KEY, { country: "", event: "", compare: "", filter: "all" });
  wire();
  refresh();
  applyMotionPreference();
}

async function start(): Promise<void> {
  status.classList.remove("sr-only");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const loaded = await loadData();
    await render(loaded);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Loaded";
    status.classList.add("sr-only");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    exampleBody.replaceChildren();
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
