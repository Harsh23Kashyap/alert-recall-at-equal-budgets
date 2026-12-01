# Third-party notices

## CenAlert artifact

censoredplanet/cenalert-paper at commit 0d15bb2f4959da60e15be30906d2ba6a85779eeb, https://github.com/censoredplanet/cenalert-paper, GPL-3.0.

- The detector code runs from `private/upstream/` and is not copied into any public file.
- The site carries excerpts of the artifact's data files: daily search-interest values from `series/012t0g/<CC>.csv` and the report fields and links from `events/custom/Community.csv`, inside `website/public/data.json` and the built `website/dist/data.json`. These excerpts keep GPL-3.0. The license text ships with the site as `website/public/licenses/LICENSE-cenalert-paper-GPL-3.0`, copied unchanged from the artifact's LICENSE file.

## Chivo and Chivo Mono

Typefaces by Omnibus-Type (The Chivo Project Authors), SIL Open Font License 1.1, taken from the Fontsource packages @fontsource/chivo and @fontsource/chivo-mono, version 5.3.0 (tarballs in the shared `cache/fontsource-5.3.0/`). Four latin woff2 files sit in `website/src/fonts/`; their license texts ship as `website/public/fonts/LICENSE-Chivo` and `website/public/fonts/LICENSE-Chivo-Mono`, unchanged.

## Unslop

Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), CC BY 4.0, commit 620163e. Its SKILL.md and references/signs.md were the method for the site's design direction and screenshot review (`website/UI-SPEC.md`, `website/UNSLOP_REVIEW.md`). No Unslop code or text is copied into the site; this notice is the credit the license asks for.

## Build tools

Vite 7.3.8 (MIT) builds the site and bundles its small module-preload helper into the site script; TypeScript 5.9.3 (Apache-2.0) type-checks it. Both are development dependencies in `website/package.json`.
