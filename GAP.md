# GAP: what CenAlert shows and what it leaves untested

Paper: Ortwein, Ablove, Huremagic, Chang, Fortuna, Ensafi, "CenAlert: Amplifying User Voices to Rally Censorship Investigation", IEEE S&P 2026. Artifact: censoredplanet/cenalert-paper at 0d15bb2f (GPL-3.0). Page numbers are PDF pages.

## Demonstrated

- Spikes in daily Google Trends interest for the <Virtual Private Network> topic line up with censorship events. Over 76 countries and 2011 to 2024, "Of 269 selected spikes, 191 are explainable, including 153 as censorship events", and 68 of the censorship spikes were not reported by the four community sources (abstract, page 1).
- Data: stitched series built from 45 downloads per country (Section 4.1). Detector: a trailing Z-score with a normality switch between thresholds z and k, Croston's method for sparse windows, and post-spike imputation, with five parameters tuned per country by NSGA-II and picked at a knee (Sections 3.2 and 3.3).
- The detector was chosen by agreement with three other detectors (Table 1, page 8: Z-score anomaly overlap 0.79, proportion agreeing 0.87), not by how many known events it finds.
- A spike counts as explained when its start lies within 6 days of a community event start (Section 4.2); spikes with no such event got a best-effort manual check of news and rising queries.
- Assumptions the claim rests on: users search for VPNs when a service is blocked, Google search stays reachable in the country, and a 6-day coincidence with a listed event is evidence of a causal link.

## Reproducible here

- The shipped series (76 countries, 5,114 days each), the selected parameters (72 countries), the community event list (`events/custom/Community.csv`, 399 events in 76 countries) and the authors' merged lists with their manual entries (`events/by_country/`) are all in the repository, so detection and date matching replay offline.
- Done on the development slice (AZ, KZ, TM; BASELINE_FIDELITY.md): the replay gives AZ 2 spikes and KZ 20, as in Figure 6; 2 of 2 and 12 of 20 explainable by date matching, as reported; and 7 of 7 top-100 dates from the authors' file appear as spike starts.
- Not reproducible from the repository: Figure 2 (raw downloads are shipped for one country only), Appendix A.1 and Section 7 (control-topic and Free-country series are not shipped), the tuning step as shipped (pymoo is missing from requirements.txt), and the manual verification.

## Weakness

- No direct accuracy measure. The meta-review states "The false/true positives of the tool are not rigorously evaluated" (Appendix B.4). The 191 of 269 explainable count mixes independent community events with explanations the authors found after seeing each spike, so it is not a recall or precision figure.
- No chance floor. A 13-day window around each event can catch a spike by coincidence, and countries with many events (VE 41, RU 36 in Community.csv) catch more by chance. The paper does not report how many matches random dates would get. On the development slice the chance expectation is small (0.73 of 22 events), but it has not been measured on the other 69 countries.
- No simple-detector comparison at equal alert volume. Table 1 compares four tuned detectors with each other. Whether the Croston routing, the normality switch, winsorizing and imputation find more real events than a plain trailing Z-score that raises the same number of alerts is untested; the paper does not run a plain detector.
- Undocumented code choices: the Z-score window holds only non-zero days, and windows leaving a sparse regime are winsorized at the top 5% (`detection.py`); the paper names neither as a design decision.

## Prior work

- CenAlert itself compares Z-score, Median Method, Isolation Forest and LOF by agreement and alert rate (Table 1), not by event recall, and never against a plain detector at equal alert count.
- Wright, Darer and Farnan (WebSci 2018, arXiv 1507.05819) detect anomalies in Tor usage per country with a rolling median and MAD threshold and compare them with a list of known events; Danezis's 2011 Tor detector (Tor tech report 2011-09-09) models per-country usage ratios. Neither uses Google Trends or compares detectors at equal alert volume.
- Wu and Keogh (arXiv 2009.13807) show many anomaly benchmarks are solved by one-line detectors, which is the reason to test a plain trailing Z-score here. Scharwachter and Muller (arXiv 2008.05788) argue that precision and recall for sequence detectors need a null model, which motivates the circular-shift floor.
- OpenAlex (searched 2026-12-01) lists CenAlert as W7166842986 with 0 citing works, so I found no later work that runs this comparison. IDEAS.md lists the searches.

## Outcomes

Primary comparison: community-event recall of CenAlert minus that of the plain trailing Z-score, with alert counts matched per country, on 371 events in 69 countries.

- Useful: CenAlert recall is higher and the 95% country-cluster bootstrap interval excludes 0. The tuned machinery then finds more independently reported events per alert than a one-line detector, which supports the design beyond the agreement test.
- Also useful, in the other direction: the control is higher with an interval that excludes 0. The machinery would then cost recall at equal alert volume.
- Tie: the interval lies inside plus or minus 7 percentage points. The machinery adds no measurable recall, and its value would have to come from elsewhere (impact ranking, fewer long alerts).
- Failure or inconclusive: fewer than 10 discordant events, an interval that crosses 0 and a margin, or CenAlert recall not above the circular-shift floor (then the date-match evaluation itself carries little information).
