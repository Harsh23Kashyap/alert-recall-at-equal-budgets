# Substance: study-010

## What an expert learns

With a plain trailing Z-score given CenAlert's alert count in each of 69 countries as its budget (it reached that count in 60 of them and raised 698 alerts in all against CenAlert's 758), CenAlert's alerts start within 6 days of 136 of 371 community-reported censorship events against 119 for the plain detector (4.6 percentage points, 95% country-bootstrap interval 1.6 to 7.7), a gain whose interval excludes 0 but whose estimate falls short of the 6.2 points predicted, while 15.0% of each detector's alerts start near a community event.

## Strongest objection

The gain rests on the 27 of 371 events where the two detectors disagree. Six of the 22 events found only by CenAlert are in one country, Venezuela, and the control raised 60 fewer alerts than CenAlert (698 against 758) because 9 of 69 countries had too few qualifying runs. Scored against one incomplete community list with one 6-day window, a margin of 17 events could come from how a few countries' event clusters line up with alert dates rather than from better detection.

What the package can say in reply, all post hoc and untested: in the 60 countries where both detectors raised the same 562 alerts, the difference is 0.043 (19 against 5 of 322 events), and without Venezuela it is 0.033 (16 against 5 of 330), but neither subset has an interval. The share of alerts near a community event does not separate the detectors (114 of 758 and 105 of 698, both 15.0%). The matching-window sweep and the alert-budget curve (IDEAS.md candidates 5 and 6) would test the objection directly and have not been run.

## Auditor verdict

Accept; the substance is not thin. Audited on 2026-12-01 by the stage 17 auditor and checked again the same day after the rework, each time by an agent that did not build this package.

- The question tests what the paper leaves untested: it runs no plain detector at an equal alert volume.
- PROTOCOL.md was sealed before either arm ran on the 69 countries, and the decision rule was applied in its written order.
- A separately written validator passed 45 of 45 checks and rejected 11 of 11 planted corruptions, and the clean rerun matched byte for byte.
- The miss against the predicted 6.2 points and the 9-country budget shortfall are reported as failures, and the objection above is answered only post hoc, which the text says.

The first audit found one fault in how the result was stated, not in the result itself: claim C1 and the site's first screen said the alert counts were equal in 69 countries, when they were equal in 60 of 69 (claim C9). The rework corrected C1, the first screen and the heading that repeated the old wording, now "Paired recall, all 69 countries". The second check recounted 60 of 69 countries, 698 control alerts and 758 CenAlert alerts from results/extension/countries.json and found the corrected sentence once on the built page.
