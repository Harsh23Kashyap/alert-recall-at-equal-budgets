# Data and licenses

## What this study reads

| Input | Source | License | Shipped here? |
|---|---|---|---|
| CenAlert artifact: detector code, stitched daily Google Trends series for the Virtual Private Network topic (2011 to 2024), tuned parameters for 72 countries, `events/custom/Community.csv` | https://github.com/censoredplanet/cenalert-paper at commit 0d15bb2f4959da60e15be30906d2ba6a85779eeb, tarball sha256 20bf28da04a52bd3af52b40ce2884e236c5c3c9d4c39d5a13c396e86ab9129d0 | GPL-3.0 | No. `scripts/fetch_inputs.py` downloads it into `private/upstream/` and checks 222 file hashes against `environment/inputs.sha256`. |
| CenAlert paper (IEEE S&P 2026) | https://censoredplanet.org/papers/cenalert.pdf (listed in `SOURCES.md`) | not stated on the PDF; read only | No. The PDF stays in `private/` and is not redistributed. |
| Python packages (40 pins plus pytest) | PyPI, resolved in `environment/uv.lock` | each package's own license | No. uv installs them into `environment/.venv/`. |
| Site build tools: Vite 7.3.8 (MIT), TypeScript 5.9.3 (Apache-2.0) | npm, pinned in `website/package-lock.json` | as listed | No. `npm ci` installs them; Vite's small module-preload helper ends up inside the built site script. |
| Chivo and Chivo Mono fonts, Fontsource 5.3.0 | npm tarballs @fontsource/chivo and @fontsource/chivo-mono | SIL Open Font License 1.1 | Yes, four woff2 files in `website/src/fonts/`, with license texts in `website/public/fonts/`. |

## What this study ships

- Our code and text (`src/`, `scripts/`, `tests/`, `validate/`, `website/` source, the Markdown files): MIT, see `LICENSE`.
- Our run outputs (`results/`): produced by our code from the GPL-3.0 inputs. The spike files and event tables in `results/extension/` hold dates and counts derived from the artifact's series and event list.
- Artifact excerpts: `website/public/data.json` and the built `website/dist/data.json` carry daily search-interest values from `series/012t0g/<CC>.csv` and report fields and links from `events/custom/Community.csv`. These excerpts keep GPL-3.0; the license text ships as `website/public/licenses/LICENSE-cenalert-paper-GPL-3.0`.

## How our code relates to the GPL-3.0 detector

`src/cenrecall/detect_one.py` adds `private/upstream/` to the import path at run time and calls the shipped `ChebyshevInequality` detector. No upstream code is copied into this package; it is fetched by `scripts/fetch_inputs.py`. Anyone who distributes our code together with the upstream detector distributes that combination under GPL-3.0, which MIT permits.

## Personal data

None. The series are aggregate search-interest values per country and day, and the community reports are public reports by Access Now, Internet Society Pulse, OONI and NetBlocks. No survey, account data or traffic capture is involved.
