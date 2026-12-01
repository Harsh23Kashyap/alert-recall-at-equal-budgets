# SELECTION: candidate papers for the Roya Ensafi package

Checked 2026-12-01. Ten candidates, all from 2023 on. Authorship and affiliations were read from each paper's first page and cross-checked against the Censored Planet lab list (https://censoredplanet.org/publications.json). Licenses were read from the LICENSE file in a shallow clone of each repository at the commit given. "Not checked" means I did not read that source's terms in this stage.

Package rule applied to every gate: no live network measurement, scanning, probing or traffic generation toward hosts we do not own. Work may use only published measurement data, saved traces or local simulation. Machine: CPU-only Apple laptop, free tools, no Docker.

No paper was named in advance, so the two papers on an earlier shortlist were considered first: candidates 1 and 2.

Score key: scientific value /30, centrality to the professor /25, headroom for a new contribution /20, scale invariance /15, application and fit /10. Total /100. A paper that fails the feasibility gate keeps its scores for the record but cannot win.

## 1. Fingerprinting Deep Packet Inspection Devices by Their Ambiguities (shortlist paper 1)

- Venue and year: ACM CCS 2025 (Taipei); arXiv 2509.09081, v1 dated 2025-09-11. The lab list records the IRTF Applied Networking Research Prize for this paper.
- Authors: Diwen Xue, Armin Huremagic, Wayne Wang (University of Michigan), Ram Sundara Raman (UC Santa Cruz), Roya Ensafi (University of Michigan). Ensafi is author 5 of 5 (last).
- Open access: https://censoredplanet.org/papers/dmap.pdf (20 pages)
- Code: https://github.com/censoredplanet/CenDPI at 8e470ac7cf8919f9c0b1ea1c019d09a3dff8c427. Go 1.23.2; the README says it needs root for raw sockets and an iptables rule. No LICENSE, COPYING or NOTICE file in the tree, so it may be read only in private/.
- Data: probes sent to DPI deployments in the wild and to open-source DPIs (zeek, nDPI, Suricata, Snort) set up by the authors. The repository holds probe definitions (YAML), not a released table of probe results.
- Gate: authorship pass; access pass; artifact fail (no license); data fail (the experiment is active probing of networks we do not own); compute fit fail (Go build, root, Linux iptables); scale fail.
- Scores: value 28, centrality 25, headroom 12, scale invariance 2, fit 1. Total 68. Not eligible.

## 2. CenPush: Blocking-Resistant Control Channel Using Push Notifications (shortlist paper 2)

- Venue and year: PoPETs 2025, DOI 10.56553/popets-2025-0153.
- Authors: Piyush Kumar Sharma, Diwen Xue, Aaron Ortwein (University of Michigan), Cecylia Bocovich (Tor Project), Harry (Independent), Roya Ensafi (University of Michigan). Ensafi is author 6 of 6 (last).
- Open access: https://petsymposium.org/popets/2025/popets-2025-0153.pdf (16 pages)
- Code: none named in the paper; a text search of the PDF found no github.com link.
- Data: none to replay. The system sends updates through Google Firebase Cloud Messaging and Apple Push Notification Service.
- Gate: authorship pass; access pass; artifact fail (no code); data fail; compute fit fail (needs developer accounts on third-party push services and live traffic through them); scale fail.
- Scores: value 22, centrality 25, headroom 10, scale invariance 2, fit 1. Total 60. Not eligible.

## 3. CenAlert: Amplifying User Voices to Rally Censorship Investigation (chosen)

- Venue and year: IEEE Symposium on Security and Privacy 2026; the PDF's Appendix B is the S&P 2026 program committee meta-review.
- Authors: Aaron Ortwein, Anna Ablove, Armin Huremagic, Luqin Chang (University of Michigan), Vinicius Fortuna (Google Jigsaw), Roya Ensafi (University of Michigan). Ensafi is author 6 of 6 (last).
- Open access: https://censoredplanet.org/papers/cenalert.pdf (19 pages)
- Code: https://github.com/censoredplanet/cenalert-paper at 0d15bb2f4959da60e15be30906d2ba6a85779eeb, GPL-3.0 (LICENSE read). Python 3.12 with pip wheels (polars, numpy, scipy, statsforecast, isotree, scikit-learn). The live dashboard version is https://github.com/censoredplanet/cenalert at dacb5eab4ead4842ca78e2f25c1d45739acd4ddb, also GPL-3.0.
- Data, all inside the repository: daily stitched Google Trends series for the <Virtual Private Network> topic for 76 countries, 2011-01-01 to 2024-12-31 (5,114 rows in the Russia file); a raw sample of 5 downloads for Türkiye; per-country selected parameters for 72 of the 76 countries (none for ER, KP, LR, ME); Pareto fronts from tuning; event lists from Access Now, Internet Society Pulse, NetBlocks, OONI reports and the authors' manual checks. The repository gives no separate data license, so the data is distributed under its GPL-3.0 LICENSE. I did not check Google Trends' own terms of use.
- Gate: authorship pass; access pass; artifact pass (GPL-3.0, pip only); data pass (the Google Trends downloads are already done and shipped, so nothing is fetched and nothing is probed); compute fit pass (detection is one online pass over 5,114 points per country; the expensive step, NSGA-II tuning at 5,000 evaluations per country, also ships its outputs); scale pass (the full 76-country study fits on the laptop, so no scale reduction is needed). Runtime on this laptop is unrun.
- Scores: value 24, centrality 25, headroom 17, scale invariance 15, fit 9. Total 90.

## 4. CenRL: A Framework for Performing Intelligent Censorship Measurements

- Venue and year: IEEE Symposium on Security and Privacy 2026; the PDF carries Artifact Evaluated and Available badges.
- Authors: Hieu Le, Armin Huremagic, Kevin Wang, Roya Ensafi (University of Michigan), Ram Sundara Raman (UC Santa Cruz). Ensafi is author 4 of 5.
- Open access: https://censoredplanet.org/papers/cenrl.pdf (19 pages)
- Code: https://github.com/r-andlab/cenrl at 362577e6f55a44fbf9021963917ea9b5ff2815ad, GPL-3.0 (LICENSE and artifact_eval/license.txt read). Python 3.11, pip. The paper gives Zenodo DOI 10.5281/zenodo.17382167; the README badge shows 10.5281/zenodo.17381989.
- Data: controlled environments use blocklists in inputs/ (GFWatch for China, Russia, Kazakhstan) as ground truth and a Tranco top-10k list with categories as the test list. No data license file in the repository; upstream terms not checked. The real-world experiments (vantage points in 15 countries) are live measurement and are out of scope here.
- Gate: authorship pass; access pass; artifact pass; data pass for the controlled environments only; compute fit pass (the README says its example controlled run takes under 5 minutes); scale pass for the simulation.
- Scores: value 23, centrality 14, headroom 15, scale invariance 13, fit 8. Total 73.

## 5. Modeling and Detecting Internet Censorship Events (CenDTect)

- Venue and year: NDSS 2024.
- Authors: Elisa Tsai, Ram Sundara Raman, Atul Prakash, Roya Ensafi (all University of Michigan). Ensafi is author 4 of 4 (last).
- Open access: https://censoredplanet.org/papers/ndss24-tsai.pdf (17 pages)
- Code: none named in the paper; a text search for repository or open-source statements found only the Citizen Lab test-list link.
- Data: public Censored Planet data, "more than 70 billion data points" from January 2019 to December 2022 per the abstract. Censored Planet data terms not checked.
- Gate: authorship pass; access pass; artifact fail (no code, so the iterative parallel DBSCAN with an adapted cross-classification distance would need reimplementing from the text); data pass but very large; compute fit only for a one-country slice; scale uncertain.
- Scores: value 24, centrality 25, headroom 13, scale invariance 7, fit 4. Total 73. Not eligible (no artifact).

## 6. CERTainty: Detecting DNS Manipulation at Scale using TLS Certificates

- Venue and year: PoPETs 2023, DOI 10.56553/popets-2023-0073; arXiv 2305.08189.
- Authors: Elisa Tsai (Censored Planet, University of Michigan), Deepak Kumar (Stanford), Ram Sundara Raman, Gavin Li, Yael Eiger, Roya Ensafi (Censored Planet, University of Michigan). Ensafi is author 6 of 6 (last).
- Open access: https://censoredplanet.org/papers/certainty.pdf (16 pages)
- Code: no CERTainty repository named. The blockpage fingerprints are published at https://assets.censoredplanet.org/ (its reference [54]); license not checked.
- Data: Censored Planet Satellite DNS data plus the authors' own HTTPS page fetches ("We perform all page fetching measurements from a vantage point in North America").
- Gate: authorship pass; access pass; artifact fail; data fail (the certificate step needs live TLS connections to resolved addresses we do not own); scale fail.
- Scores: value 22, centrality 25, headroom 11, scale invariance 3, fit 2. Total 63. Not eligible.

## 7. Advancing the Art of Censorship Data Analysis

- Venue and year: FOCI 2023.
- Authors: Ram Sundara Raman, Apurva Virkud (University of Michigan), Sarah Laplante, Vinicius Fortuna (Google Jigsaw), Roya Ensafi (University of Michigan). Ensafi is author 5 of 5 (last).
- Open access: https://censoredplanet.org/papers/censorship-data-analysis.pdf (10 pages)
- Code: https://github.com/censoredplanet/censoredplanet-analysis at 31830c6efaa32c448810a8f6a9734bdfd61cdaf1, Apache-2.0 (LICENSE read). Its README says the pipeline creates BigQuery tables and needs a "devoted Google Cloud project to run in. It is not recommended to run yourself".
- Data: public Censored Planet raw data and CAIDA prefix-to-AS data; terms not checked.
- Gate: authorship pass; access pass; artifact pass; data pass; compute fit fail for the paper's form (cloud account); scale partial.
- Scores: value 15, centrality 25, headroom 9, scale invariance 8, fit 5. Total 62. Not eligible as run by the paper.

## 8. Network Responses to Russia's Invasion of Ukraine in 2022: A Cautionary Tale for Internet Freedom

- Venue and year: USENIX Security 2023.
- Authors: Reethika Ramesh, Ram Sundara Raman, Apurva Virkud (University of Michigan), Alexandra Dirksen (TU Braunschweig), Armin Huremagic (University of Michigan), David Fifield, Dirk Rodenburg, Rod Hynes (Psiphon), Doug Madory (Kentik), Roya Ensafi (University of Michigan). Ensafi is author 10 of 10 (last).
- Open access: https://censoredplanet.org/papers/russia_usenix_22.pdf (18 pages)
- Code: GeoInspector, https://github.com/censoredplanet/geoinspector (named in the paper; license not checked).
- Data: Censored Planet data plus the authors' live geoblocking and in-country measurements, Psiphon metrics and Kentik data.
- Gate: authorship pass; access pass; artifact partial; data fail (the main measurements are live, and the Psiphon and Kentik data are not public); scale fail.
- Scores: value 24, centrality 25, headroom 9, scale invariance 4, fit 2. Total 64. Not eligible.

## 9. Fingerprinting Obfuscated Proxy Traffic with Encapsulated TLS Handshakes

- Venue and year: USENIX Security 2024.
- Authors: Diwen Xue (University of Michigan), Michalis Kallitsis (Merit Network), Amir Houmansadr (UMass Amherst), Roya Ensafi (University of Michigan). Ensafi is author 4 of 4 (last).
- Open access: https://censoredplanet.org/papers/sec24-xue.pdf (18 pages)
- Code: none named for the classifier; the PDF's github.com links point only to proxy tools.
- Data: traffic inside a mid-size ISP "serving upwards of one million users"; not public.
- Gate: authorship pass; access pass; artifact fail; data fail; scale fail.
- Scores: value 27, centrality 25, headroom 13, scale invariance 3, fit 2. Total 70. Not eligible.

## 10. CenKL: Information-Theoretic Visibility into Censorship Circumvention Traffic Patterns

- Venue and year: IEEE Symposium on Security and Privacy 2027 (lab list).
- Authors: Aaron Ortwein, Armin Huremagic (University of Michigan; Johannes Kepler University Linz), Shabbir Hussain (University of Michigan), Holly Bergen, Joshua J. Daymude (Arizona State University), Diwen Xue (CUHK), Jedidiah R. Crandall (Arizona State University), Roya Ensafi (University of Michigan). Ensafi is author 8 of 8 (last).
- Open access: https://censoredplanet.org/papers/cenkl.pdf (18 pages)
- Code: https://github.com/censoredplanet/obfuscation at 63caf4199358e697b3dec9fe01a3806a106c4a7a. No LICENSE file in the tree, so private use only.
- Data: real-world TLS traffic collected at an ISP, plus a testbed in which "Each proxy client and server runs in a separate Docker" container.
- Gate: authorship pass; access pass; artifact fail (no license); data fail (ISP traffic not public); compute fit fail (Docker is not allowed here); scale fail.
- Scores: value 25, centrality 25, headroom 13, scale invariance 3, fit 1. Total 67. Not eligible.

## Winner and why

Chosen paper: CenAlert (candidate 3, total 90 of 100). It is the only candidate that passes all six gates and is led by Ensafi as senior author. Its primary experiment runs offline from data the authors already published, with pip-installable Python and nothing sent to any host we do not own. CenRL (73) also passes, but Ensafi is fourth of five authors there, and its real-world half cannot be run under the package rule. the initial candidate list paper 1 (DPI fingerprinting) has the highest scientific value of the ten (28 of 30) but needs active probing and a Linux raw-socket testbed, and its repository has no license.

Headroom that CenAlert leaves open, kept as candidates for the gap stage and not yet tested:

- the paper rates spike quality only through agreement between algorithms and date matching (its meta-review lists "The false/true positives of the tool are not rigorously evaluated"), so detection can be scored directly against the shipped event lists;
- the 6-day matching window and the knee-point parameter choice are fixed in the paper, and their effect on the reported counts is not measured;
- the code makes choices the paper leaves out or states only in passing: the Z-score mean and standard deviation are taken over the previous w non-zero days (the paper says "non-zero" only in its intermittency paragraph), and the window is winsorized at the top 5% when it leaves a sparse regime (the paper never mentions winsorizing). Each can be tested one at a time.
