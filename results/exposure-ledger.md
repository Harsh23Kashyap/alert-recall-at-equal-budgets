# Exposure ledger

What was looked at before the seal, and on which countries. Evaluation cohort: the 69 countries with shipped parameters other than AZ, KZ and TM.

| When (IST, 2026-12-01) | What | Countries | Outcome data seen? |
|---|---|---|---|
| stages 1 to 3 | Paper read in full, including Figure 6, Table 4 and the top-100 text | all | the paper's own reported results only |
| about 12:23 to 12:26 | Top-100 file rows counted per country and type; community events counted per country | all 76 | the authors' published labels and event lists; no output of our methods |
| about 12:26 | Series length and zero share | AZ, KZ, TM | input data only |
| 12:29 to 12:31 | CenAlert replay (BASELINE_FIDELITY.md) | AZ, KZ, TM | yes, development slice |
| 12:32 | Power check: control detector, recall, rotation floor (`results/power-check-dev.json`) | AZ, KZ, TM | yes, development slice |
| 12:36 | Same power check after adding the sparse and dense split (`results/power-check-dev-2.json`) | AZ, KZ, TM | yes, same numbers |
| 12:32 and 12:37 | Eligible event counts (371, first inside the 12:32 power check) and zero share per country (44 sparse countries with 148 events, 25 dense with 223) | 69 cohort countries | no: event list, window parameter and series values only, no detector run |
| 12:41 | Development-slice analysis repeated in memory after adding the rotation-floor rule to the decision; not saved | AZ, KZ, TM | yes, same numbers |

No detector, control or recall computation has run on any cohort country. Design changes made after seeing development-slice outputs are listed in PROTOCOL.md under Analysis plan.
