# Third-party notices

## Product licence

WebUtils is licensed under the MIT License. See `LICENSE`.

## What ships

WebUtils ships as single HTML files. No third-party code is copied into this
repository. Some apps load libraries from a CDN (jsDelivr, cdnjs or UNPKG) when
the page opens. The table below names every library those pages load, and the
libraries bundled inside them. Licence texts are in `sbom/licenses` and ship
with each SBOM build next to this file.

The software bill of materials is `sbom/vendored.cdx.json` (CycloneDX 1.6,
written by hand). The table is checked against it by
`python tools/notices.py --check`. Do not edit the table by hand: run
`python tools/notices.py --write`. Build and check steps are in
`sbom/README.md`.

## Licence terms that need attention

* MIT, ISC, BSD and Zlib components: the copyright notice and licence text
  must travel with a copy. The texts are in `sbom/licenses`.
* Apache-2.0: `@swc/helpers` and the Roboto fonts embedded in the pdfmake
  `vfs_fonts.js` file. The licence text is `sbom/licenses/apache-2.0.txt`.
  Neither ships a NOTICE file.
* Dual licences: `dompurify` is MPL-2.0 or Apache-2.0 and is used under
  Apache-2.0. `jszip` is MIT or GPL-3.0-or-later and is used under MIT.
* `pako` 1.0.11 is MIT and Zlib. Both texts are in `sbom/licenses/pako-1.0.11.txt`.
* BlueOak-1.0.0: `sax`. The text is `sbom/licenses/sax-1.8.1.txt`.
* `codemirror`: the cdnjs release is labelled 6.65.7 but is the CodeMirror 5
  line (see the README). The licence text is from the CodeMirror 5.65.7 npm
  package. Same project, same MIT licence.

## Packages

<!-- packages:start -->
| Name | Version | Declared licence | Where | Used by |
| --- | --- | --- | --- | --- |
| @swc/helpers | 0.5.24 | Apache-2.0 | inside pdfmake 0.3.11 (via fontkit) |  |
| codemirror | 6.65.7 | MIT | CDN | contentstudio, notes, static-page-generator, zip-workbench |
| docx | 9.11.0 | MIT | CDN | markdown-documents |
| dompurify | 3.2.6 | MPL-2.0 OR Apache-2.0 | CDN | contentstudio, notes |
| fflate | 0.8.2 | MIT | CDN | notes, repo2prompt, zip-workbench |
| jszip | 3.10.2 | MIT OR GPL-3.0-or-later | inside docx 9.11.0 |  |
| marked | 12.0.2 | MIT | CDN | contentstudio, notes, static-page-generator |
| marked | 18.1.1 | MIT | CDN | markdown-documents |
| pako | 1.0.11 | MIT AND Zlib | inside docx 9.11.0 (via jszip) and pdfmake 0.3.11 (via png-js) |  |
| pdfmake | 0.3.11 | MIT | CDN | markdown-documents |
| png-js | 1.1.0 | MIT | inside pdfmake 0.3.11 (via pdfkit) |  |
| Roboto | embedded in pdfmake vfs_fonts.js | Apache-2.0 | inside pdfmake 0.3.11 |  |
| sax | 1.8.1 | BlueOak-1.0.0 | inside docx 9.11.0 (via xml-js) and pdfmake 0.3.11 (via xmldoc) |  |

Reviewed entries, by exact version (`REVIEWED_PACKAGES` in `tools/check_licenses.py`):

* `dompurify 3.2.6`: Dual licence, MPL-2.0 or Apache-2.0. Used under Apache-2.0. The file is loaded unmodified from a CDN, so no MPL file is changed.
* `jszip 3.10.2`: Dual licence, MIT or GPL-3.0-or-later. Used under MIT. It is inside the docx browser bundle.
* `opener 1.5.2`: Dual licence, WTFPL or MIT. Used under MIT. Dev tool of http-server; it does not ship.
* `union 0.5.0`: No licence field in package.json. The LICENSE file in the package is the MIT text (Charlie Robbins and contributors). Dev tool of http-server; it does not ship.
<!-- packages:end -->

## Not shipped

`package.json` and `package-lock.json` list the Playwright test tools and
`http-server`. They are development tools and are not part of any app.
`tools/check_licenses.py` still checks their licences.

## Open items

Lines marked OPEN (the word, then a colon, at the start of the item) name a
component and the fact that is still missing. They are allowed in the source
repository. `tools/check_notices_open.py` fails a closed-build release while
any remain. WebUtils has no closed build.

* OPEN: pdfmake 0.3.11 and docx 9.11.0: the nested packages above come from the npm dependency tree of each version. They were not matched against the minified CDN bundle files, so a nested package may be missing from the table (Grant or counsel).
* OPEN: Roboto in pdfmake `vfs_fonts.js`: the font version is not stated in the package, and the Apache-2.0 copyright line for Roboto is not in this repository (Grant or counsel).
* OPEN: codemirror 6.65.7: why cdnjs labels a CodeMirror 5 build as 6.65.7, and whether the pages should pin 5.65.x instead (Grant).
