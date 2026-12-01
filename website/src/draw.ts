// The signature figure: one country's daily search interest around one reported event, the matching window as a
// highlighter band with ink bracket ends, and CenAlert's alert runs as ink marks on a rail above the trace.
export interface Alert { start: string; end: string; offset: number }
export interface TraceInput { start: string; excerpt_first: string; excerpt: number[]; excerpt_alerts: Alert[] }

const DAY = 86400000;
export const toDay = (s: string): number => Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) / DAY;
export const isoDay = (d: number): string => new Date(d * DAY).toISOString().slice(0, 10);

const esc = (s: string): string => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (v: number): string => (Math.round(v * 10) / 10).toString();

export function traceSvg(ev: TraceInput, windowDays: number, width: number, height: number, label: string, compact = false): string {
  const fs = compact ? 14 : 12;
  const padL = compact ? 36 : 40, padR = compact ? 8 : 16, rail = fs + 14, bottom = fs + 18;
  const first = toDay(ev.excerpt_first);
  const n = ev.excerpt.length;
  const last = first + n - 1;
  const e = toDay(ev.start);
  const dx = (width - padL - padR) / n;
  const x = (d: number) => padL + (d - first) * dx;
  const max = Math.max(1, ...ev.excerpt);
  const plotTop = rail + 16;
  const plotBottom = height - bottom;
  const y = (v: number) => plotBottom - (v / max) * (plotBottom - plotTop);
  const b0 = Math.max(first, e - windowDays);
  const b1 = Math.min(last, e + windowDays);
  const bx0 = x(b0), bx1 = x(b1) + dx;
  const parts: string[] = [];
  parts.push(`<rect class="t-band" x="${bx0.toFixed(1)}" y="${plotTop - 8}" width="${(bx1 - bx0).toFixed(1)}" height="${(plotBottom - plotTop + 8).toFixed(1)}"/>`);
  parts.push(`<path class="t-bracket" d="M${(bx0 + 6).toFixed(1)} ${plotTop - 8}H${bx0.toFixed(1)}V${plotBottom}H${(bx0 + 6).toFixed(1)}M${(bx1 - 6).toFixed(1)} ${plotTop - 8}H${bx1.toFixed(1)}V${plotBottom}H${(bx1 - 6).toFixed(1)}"/>`);
  parts.push(`<line class="t-base" x1="${padL}" x2="${width - padR}" y1="${plotBottom}" y2="${plotBottom}"/>`);
  const ex = x(e) + dx / 2;
  parts.push(`<line class="t-day" x1="${ex.toFixed(1)}" x2="${ex.toFixed(1)}" y1="${plotTop - 8}" y2="${plotBottom}"/>`);
  let d = `M${x(first).toFixed(1)} ${y(ev.excerpt[0]).toFixed(1)}`;
  ev.excerpt.forEach((v, i) => { d += `V${y(v).toFixed(1)}H${x(first + i + 1).toFixed(1)}`; });
  parts.push(`<path class="t-line" d="${d}"/>`);
  parts.push(`<text class="t-label" x="${padL}" y="${fs + 2}">CenAlert alert starts</text>`);
  for (const a of ev.excerpt_alerts) {
    const s = toDay(a.start);
    const t = Math.min(toDay(a.end), last);
    const sx = x(s) + dx / 2;
    parts.push(`<line class="t-run" x1="${(x(s) + 1).toFixed(1)}" x2="${Math.max(x(t) + dx - 1, x(s) + 2).toFixed(1)}" y1="${rail}" y2="${rail}"/>`);
    parts.push(`<path class="t-tick" d="M${(sx - 5).toFixed(1)} ${rail + 3}H${(sx + 5).toFixed(1)}L${sx.toFixed(1)} ${rail + 11}Z"/>`);
  }
  parts.push(`<text class="t-text" x="${padL - 6}" y="${plotBottom}" text-anchor="end">0</text>`);
  parts.push(`<text class="t-text" x="${padL - 6}" y="${plotTop + 4}" text-anchor="end">${r1(max)}</text>`);
  const by = height - 8;
  parts.push(`<text class="t-text" x="${padL}" y="${by}">${isoDay(first)}</text>`);
  parts.push(`<text class="t-text" x="${ex.toFixed(1)}" y="${by}" text-anchor="middle">${isoDay(e)}</text>`);
  parts.push(`<text class="t-text" x="${width - padR}" y="${by}" text-anchor="end">${isoDay(last)}</text>`);
  return `<svg viewBox="0 0 ${width} ${height}"${compact ? ' class="compact"' : ""} role="img" aria-label="${esc(label)}" focusable="false">${parts.join("")}</svg>`;
}
