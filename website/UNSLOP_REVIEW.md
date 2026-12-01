# Unslop review: study-010 site

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md, applied to rendered screenshots. Reviewed 2026-12-01.

What I looked at, as images: `qa/screenshots/desktop-home.png` and `desktop-dark.png` from the passing QA run of 14:26 IST, then section crops of the same build at 1440 wide, 390 wide, 390 wide with 250% text and 768 wide with 200% text (the full-page enlarged-text screenshots are too tall to read whole), then the same views again after each fix.

Direction checked against: printout desk, graphite on paper, one highlighter accent, the matching window as the one rich element (UI-SPEC.md).

## Signs found and fixed

| Sign (signs.md group) | Where | Fix |
|---|---|---|
| Dead empty band under the first screen (Layout) | 1440 by 900: the hero was forced to the viewport height and centred, leaving about 150px of bare desk above "What this page covers" | Dropped the viewport min-height; the saved-example sheet reserves its own height, so loading still causes no shift (Lighthouse CLS 0 desktop, 0.023 mobile) |
| Things not lined up (Spacing) | Evidence sheet: the report, window and country fact lists each sized their label column to its own longest label, so the values started at three different x positions | One 14rem label column for all three lists on wide screens; they stack below 64rem |
| Equal cards side by side (Components) | "More measures": six equal cards, four then two, stretched to the tallest one with empty interiors | Three columns, cards sized to their content, the post-hoc and checks cards two columns wide; the checks moved out of the long right half, so the paper and extension halves end closer together |
| Template meta (Type) | A mono "Evidence:" line under every claim | Evidence labels now sans and muted; mono stays for dates, codes and figures |
| Uneven rhythm in text columns (Type) | Automatic hyphenation broke many words in desktop columns ("in-terval", "re-ports") | Hyphenation off above 40rem, kept on phones where 250% text needs it |
| Long raw data in the hero (Copy) | The saved example repeated the report's duplicated services list | The hero keeps "Reported by ..."; the full report fields stay in the desk |
| Squeezed column at 200% text (Layout) | "What this page covers" kept a wide label column on the tablet and pressed its text into a narrow strip | That list stacks label over text at every width |
| Chart text that does not grow (Details) | At 200% and 250% the trace's axis and rail labels stayed at their 100% size beside doubled body text | The trace's minimum width is set in rem inside its scrolling region, so the figure and its labels grow with the text; the hero figure uses a 360-wide drawing with 14px labels so they stay readable on a phone |
| Dates broken at a hyphen (Copy) | Phone: "report starting 2019-05-" then "13" | Dates in titles never wrap |
| Fixed-size marks (Details) | The hit and miss squares stayed 12px at enlarged text | Sized in em |

QA failures fixed before the review (kept in `qa/history/`): the `hidden` attribute lost to `display` rules, so Play stayed visible under reduced motion; the export button, a long command and the title overflowing at 250% on a phone; verdict text squeezed beside dates at 250%; a 1px screen-reader status counted as a squeezed column.

## Checked and not present

Hue gradients, gradient text, glows, coloured shadows, neon borders, blobs; emoji; uppercase tracked labels; weights above 500; italic emphasis; exclamation marks; trailing periods on headings, labels and buttons; hype words; badges; looping, bouncy or entrance motion (the only motion is the user-started walk-through and 120 ms colour changes). One accent: the highlighter fills the window band, the two primary buttons, the selected event's edge and the verdict tag, and never sits as text on paper.

## Judgment calls left as they are

- The highlighter yellow is fluorescent on purpose, because the page's object is a highlighted window on a printed trace. In dark mode the band is a dim olive so light text stays readable, and the ink bracket ends carry its meaning in both modes.
- The country picker is a native select of 69 entries. A type-to-search field would be quicker for a reader who knows the country; it was not built in this stage.
- The desk trace scrolls sideways inside its named region at 200% and 250% text rather than shrinking its labels.

Template check: with another product's name swapped in, the first screen stops making sense, because its figure is this study's 13-day matching window drawn on a real search-interest trace with CenAlert's real alert.

## QA after the fixes

Eight QA runs in all; the first seven reports are in `qa/history/`. Runs 1 and 2 failed 4 and 1 checks (listed above), run 3 passed 41 of 41 and was the one reviewed. Runs 4 and 5, after the fixes, passed 41 of 41. Run 6 failed 1 check: Lighthouse mobile performance 74, with total blocking time 1,520 ms while the machine's load average was about 237 from other jobs; the first render was then split into smaller tasks and country names cached. Run 7 passed 41 of 41: Lighthouse localhost lab mobile performance 100, accessibility 100, CLS 0.022; desktop 100, 100, CLS 0.015. Run 8, the current `qa/qa-report.json`, followed the rework of the C1 sentence, the recall heading, the rerun note and the 404 home link, and passed 41 of 41: mobile 100, 100, CLS 0.024; desktop 100, 100, CLS 0.015. Its desktop-home, phone-home, desktop-expanded and phone-404-250 screenshots were looked at again: the lead claim is two lines longer on desktop, the first-screen action is still above the fold on desktop and phone, and no new sign appeared. Not verified: a spoken screen-reader session and a usability study with people.
