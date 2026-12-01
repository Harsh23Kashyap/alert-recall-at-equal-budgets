# UI-SPEC: study-010 site

Written 2026-12-01 before any site code. The site starter in this folder supplies the loading, Retry, storage, playback, export and projection plumbing; this file sets the design that goes on top of it.

## Audience and job

Readers: Roya Ensafi's lab and other censorship-measurement researchers who know CenAlert, and a reviewer who does not. The page has one job: show, on the first screen, whether CenAlert's alerts find more community-reported censorship events than a plain trailing Z-score that raises the same number of alerts, with the denominators, the control's result, one real event drawn as evidence and one action (open the event desk). Below that, the paper half (what CenAlert set out to do, its method in plain terms, what we replayed and how close it came) and our half (the extension, its result, what failed), then the event desk where a visitor picks a real event, reads its evidence, compares it with a second event and downloads a case sheet that `tools/check_export.py` checks.

## Direction

- Product: an independent check of one claim about CenAlert, built from the paper's own artifact.
- Character: watchful, exact, unhurried.
- World: an analyst's desk with a printed search-interest trace and a pile of outage reports, where the dates that matter get marked with a highlighter.
- Moment: the trace excerpt around one reported event, with the matching window marked in highlighter and CenAlert's alert starts as ink ticks. It is the one rich element per screen; everything else is graphite on paper.
- Signature: the highlighter band. Each community-reported event is a band from 6 days before to 6 days after its start, the matching window of the protocol (an alert start s matches an event start e when |s - e| is at most 6 days). It appears only where an event window is shown: the trace, the event list markers and the case sheet.

Critique against defaults before building: a cream page with a serif and a terracotta accent, or a dark page with one neon accent, would fit any study. A printout with a highlighter belongs to this one, because the evaluation really is "mark a window around each reported date and see whose alerts fall inside".

## Type pairing

Chivo for headings and text, Chivo Mono for dates, country codes and figures (both OFL-1.1, from Fontsource 5.3.0, latin subset, self-hosted in `public/fonts/`, two weights each: 400 and 500). Chivo is a sturdy grotesque that reads like report text; its mono sibling sets dates in fixed columns, which matters because the page is mostly dates. No third family. Weights 400 and 500 only; hierarchy from size and ink role, never from 700 or above. Sentence case, no tracked uppercase labels, no italic emphasis. `font-variant-numeric: tabular-nums` on every figure.

Scale (rem, root 16px): 0.8125 meta, 0.875 small, 1 body, 1.25 card titles, 1.5625 section headings, 2.25 page title (2 on phones). Line height 1.55 body, 1.2 headings. Body measure capped at 68ch.

## Palette with contrast

One graphite ramp, slightly cool, and one accent: highlighter yellow `#eef200`. The accent is never text on paper (it fails there, 1.17 to 1); it is a fill behind ink (13.81 to 1), the window band, the primary button and the selected event marker. Ratios computed with `python3 -m prt contrast` on `palette.json`.

| Role | Light | Dark | Contrast on sheet (light, dark) |
|---|---|---|---|
| Desk (page) | `#eef0ec` | `#131518` | |
| Sheet (surface) | `#fbfbf9` | `#1b1e22` | |
| Ink (primary text, CenAlert ticks, bracket ends) | `#1b1e22` | `#eceded` | 16.15, 14.26 |
| Ink 2 (secondary text, trace line) | `#454a52` | `#c3c7cc` | 8.61, 9.85 |
| Ink 3 (muted text, control marks) | `#5c626b` | `#9ba1a9` | 5.94, 6.42 |
| Rule (hairline, decoration only) | `#dcdcdb` | `#3c3f42` | not a meaningful line |
| Highlighter (accent) | `#eef200` | `#eef200` | ink on it 13.81 |
| Band (accent mixed into the sheet) | `#f4f670` | `#494d1b` | ink on it 14.55, 7.58 |

The band fill alone is too faint to carry meaning (1.11 and 1.88 to 1), so every band has ink bracket ends and a text label; the fill is emphasis only. No gradients, glows or coloured shadows. Semantic red and green are not used: a miss is a hollow mark and a word, a hit is a filled mark and a word.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Sheets pad 24 (16 on phones), page edges 32 (16 on phones), 48 between sections, 8 between a heading and its text. Controls at least 44px tall (from `base.css`). Radius: 8 on controls, 12 on sheets, 4 on inner marks; the nesting rule holds (inner = outer minus padding, floor 4).

## Layout archetype

Printout desk:

```
+------------------------------------------------------------------+
| question (h1)                 |  saved event sheet               |
| finding with denominators     |  Sri Lanka, 2019-05-13           |
| control result                |  [trace excerpt + band + ticks]  |
| [Open the event desk]         |  verdict stamps                  |
+------------------------------------------------------------------+
| The paper (left sheet)        |  Our extension (right sheet)     |
+------------------------------------------------------------------+
| Event desk, full width: country picker, verdict filter, event   |
| list | evidence sheet with the big trace | compare | play | export |
+------------------------------------------------------------------+
| closed disclosures: how the desk works, methods and limits,     |
| evidence files, sources and licenses                             |
+------------------------------------------------------------------+
```

Split hero at 1440 and 768 wide (text left, sheet right, centred against each other); one column on phones with the sheet after the action. Every claim sentence sits under a heading that names its own setting (for example "Within 1 day of the event start" for the 1-day counts, "Post-hoc counts, no test" for the post-hoc ones). Label and value facts use `.pair-list`; card rows use `.stack-grid`; the trace sits in a focusable `.scroll-region` with `role="region"`.

## Signature visualisation

The trace excerpt, drawn in SVG from the projected data: the country's daily search interest in the Virtual Private Network topic (Google Trends units, 0 to 100) as a step line over the days around one event, the 13-day window as a highlighter band with ink bracket ends, each CenAlert alert start as an ink tick above the trace, and the control's verdict as a stamp under the band. The sealed run does not write the control's alert dates, so the control gets a verdict and no ticks; the legend says so. Axis labels in Chivo Mono, muted; no grid other than a baseline and the event day.

## Control states

Every control has default, hover (surface step), focus (3px ink outline, 2px offset), pressed (aria-pressed with a filled marker), and disabled where it applies. Loading: `#status` with `aria-busy="true"` and the saved event sheet holding its size with a plain "Loading saved results" line, so nothing shifts. Error: an explained message and a Retry button. Empty filter result: "No events in this country match the filter" with the count per verdict beside the filter.

## Motion

None on load. One user-started walk-through steps the selected country's events in date order, one step every 1.6 s, then stops; Pause and Reset sit next to it; a hidden tab pauses it; under reduced motion the Play button is hidden and the event list is the way to step. Hover changes colour only, 120 ms, one ease-out curve. No looping or decorative animation.

## Copy tone

Plain, specific, past tense for what ran. Claim sentences are copied exactly from `claims.json` and every number in the page text comes from a claim's `display_values` (or `claims-allow.txt` for the licence version); per-event dates and counts in the desk come from the validated projection in `public/data.json`, which `build/check_projection.py` compares back to `results/`. Headings and buttons carry no trailing period, no exclamation marks, no hype.

## References used

1. CenAlert's own dashboard view, `auxiliary_data/dashboard_event_view.png` in the artifact: daily values drawn as a step line with the spike marked on it, an event list beside a summary panel. Decision: keep the step line and the list-plus-sheet pairing; drop the impact circles and red spike lines, and mark the evaluation's window instead.
2. The paper's matching rule (spike start within 6 days of a community event start) and PROTOCOL.md's reversal of it (event to alert). Decision: the band is exactly that window, drawn the same way everywhere.
3. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md. Decision: quiet graphite chrome, one bright element per screen, no tracked uppercase labels, weights 400 and 500, stat facts as plain numbers with no decoration, and the screenshot review in UNSLOP_REVIEW.md.
4. The /ui skill's design-lead method and colour rule. Decision: write the token system and signature first and test them against the default looks (cream with terracotta, near-black with one neon accent), measure contrast in code, keep focus visible and hover optional. Its floating toolbar, page editor and custom cursor are not used: this page's contract is the package standard, which tests browser text at 200% and 250% instead of an on-page scaler, and an editor would add storage and tab stops the QA does not cover.
