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
* Apache-2.0: `@swc/helpers` (see the open item below) and the Google decoder
  code in `brotli`. The licence text is `sbom/licenses/apache-2.0.txt`.
  Neither ships a NOTICE file.
* Dual licences: `dompurify` is MPL-2.0 or Apache-2.0 and is used under
  Apache-2.0. `jszip` is MIT or GPL-3.0-or-later and is used under MIT.
* BlueOak-1.0.0: `sax`. The text is `sbom/licenses/sax-1.8.1.txt`.
* `codemirror`: the cdnjs files labelled 6.65.7 are byte-for-byte the
  CodeMirror 5.65.7 files, checked for all 7 URLs the pages load. Only the
  version string in `codemirror.min.js` differs. The licence text is from the
  CodeMirror 5.65.7 npm package.
* `brotli`: the package says MIT but ships no MIT text. The decoder source
  files carry a Google Apache-2.0 header. Both are listed.

### Roboto (inside pdfmake `vfs_fonts.js`)

Roboto 3.014, SIL Open Font License 1.1, unmodified. Copyright 2011 The
Roboto Project Authors (https://github.com/googlefonts/roboto-classic). The
version and copyright come from the name table of the embedded
`Roboto-Regular.ttf`. The full text is `sbom/licenses/roboto-ofl-1.1.txt`.

### Adobe Core14 AFM font metrics (bundled in pdfmake, from pdfkit)

The pdfmake files `standard-fonts/Times.js` and `standard-fonts/Courier.js`
carry Adobe's Core 14 AFM font metrics (Times-Roman, Times-Bold, Times-Italic,
Times-BoldItalic, Courier, Courier-Bold, Courier-Oblique, Courier-BoldOblique).
The pdfmake MIT licence does not cover them. Grant ruled that they are allowed
with this notice. Adobe's licence paragraph, copied word for word from
`MustRead.html`, kept in the pdfkit repository next to the `.afm` data
(`lib/font/data/MustRead.html`):

> This file and the 14 PostScript(R) AFM files it accompanies may be used, copied, and distributed for any purpose and without charge, with or without modification, provided that all copyright notices are retained; that the AFM files are not distributed without this file; that all modifications to this file or any of the AFM files are prominently noted in the modified file(s); and that this paragraph is not modified. Adobe Systems has no responsibility or obligation to support the use of the AFM files. 

Note of changes: pdfkit and pdfmake converted the metrics to JavaScript. The
Adobe copyright lines (for example "Copyright (c) 1985, 1987, 1989, 1990,
1993, 1997 Adobe Systems Incorporated.  All Rights Reserved.") are still inside
the AFM strings in both files, checked in the files served by jsDelivr for
pdfmake 0.3.11. The same text is in `sbom/licenses/adobe-core14-afm.txt`.

### pako 1.0.11 (inside docx and pdfmake)

MIT, and Zlib for the parts ported from zlib. Copyright (C) 2014-2017 by
Vitaly Puzrin and Andrei Tuputcyn (MIT). Zlib terms and copyright, from the
header of `lib/zlib/deflate.js`:

```
(C) 1995-2013 Jean-loup Gailly and Mark Adler
(C) 2014-2017 Vitaly Puzrin and Andrey Tupitsin

This software is provided 'as-is', without any express or implied
warranty. In no event will the authors be held liable for any damages
arising from the use of this software.

Permission is granted to anyone to use this software for any purpose,
including commercial applications, and to alter it and redistribute it
freely, subject to the following restrictions:

1. The origin of this software must not be misrepresented; you must not
  claim that you wrote the original software. If you use this software
  in a product, an acknowledgment in the product documentation would be
  appreciated but is not required.
2. Altered source versions must be plainly marked as such, and must not be
  misrepresented as being the original software.
3. This notice may not be removed or altered from any source distribution.
```

The MIT text is in `sbom/licenses/pako-1.0.11.txt`, with the Zlib terms.

## Packages

<!-- packages:start -->
| Name | Version | Declared licence | Used under | Where | Used by |
| --- | --- | --- | --- | --- | --- |
| @swc/helpers | 0.5.24 | Apache-2.0 |  | inside pdfmake 0.3.11 (via fontkit) |  |
| Adobe Core14 AFM font metrics | 1997 | LicenseRef-Adobe-Core14-AFM | LicenseRef-Adobe-Core14-AFM | inside pdfmake 0.3.11 (standard-fonts/Times.js and Courier.js) |  |
| brotli | 1.3.3 | MIT AND Apache-2.0 |  | inside pdfmake 0.3.11 (via fontkit) |  |
| codemirror | 6.65.7 | MIT |  | CDN | contentstudio, notes, static-page-generator, zip-workbench |
| docx | 9.11.0 | MIT |  | CDN | markdown-documents |
| dompurify | 3.2.6 | MPL-2.0 OR Apache-2.0 | Apache-2.0 | CDN | contentstudio, notes |
| fflate | 0.8.2 | MIT |  | CDN | notes, repo2prompt, zip-workbench |
| hash.js | 1.1.7 | MIT |  | inside docx 9.11.0 |  |
| jszip | 3.10.2 | MIT OR GPL-3.0-or-later | MIT | inside docx 9.11.0 |  |
| marked | 12.0.2 | MIT |  | CDN | contentstudio, notes, static-page-generator |
| marked | 18.1.1 | MIT |  | CDN | markdown-documents |
| nanoid | 6.0.2 | MIT |  | inside docx 9.11.0 |  |
| pako | 1.0.11 | MIT AND Zlib |  | inside docx 9.11.0 (via jszip) and pdfmake 0.3.11 (via png-js) |  |
| pdfmake | 0.3.11 | MIT |  | CDN | markdown-documents |
| png-js | 1.1.0 | MIT |  | inside pdfmake 0.3.11 (via pdfkit) |  |
| Roboto | 3.014 | OFL-1.1 |  | inside pdfmake 0.3.11 (vfs_fonts.js) |  |
| sax | 1.8.1 | BlueOak-1.0.0 |  | inside docx 9.11.0 (via xml-js) and pdfmake 0.3.11 (via xmldoc) |  |
| svg-to-pdfkit | b091ebd4e7b7d2310eb1003511cd5de480f7e0e1 | MIT |  | inside pdfmake 0.3.11 (build-time dependency, in the bundle) |  |
| xml-js | 1.6.11 | MIT |  | inside docx 9.11.0 |  |

Reviewed entries, by exact version (`REVIEWED_PACKAGES` in `tools/check_licenses.py`):

* `adobe core14 afm font metrics 1997`: used under LicenseRef-Adobe-Core14-AFM. Grant's ruling: allowed with a notice. The Adobe Core 14 AFM metrics in pdfmake Times.js and Courier.js are not covered by the pdfmake MIT licence. The notice in THIRD_PARTY_NOTICES.md holds Adobe's licence paragraph word for word and the note of changes.
* `dompurify 3.2.6`: used under Apache-2.0. Dual licence, MPL-2.0 or Apache-2.0. Used under Apache-2.0. The file is loaded unmodified from a CDN, so no MPL file is changed.
* `jszip 3.10.2`: used under MIT. Dual licence, MIT or GPL-3.0-or-later. Used under MIT. It is inside the docx browser bundle.
* `opener 1.5.2`: used under MIT. Dual licence, WTFPL or MIT. Used under MIT. Dev tool of http-server; it does not ship.
* `union 0.5.0`: used under MIT. No licence field in package.json. The LICENSE file in the package is the MIT text (Charlie Robbins and contributors). Dev tool of http-server; it does not ship.
<!-- packages:end -->

## Not shipped

`package.json` and `package-lock.json` list the Playwright test tools and
`http-server`. They are development tools and are not part of any app.
`tools/check_licenses.py` still checks their licences.

## Open items

Lines marked OPEN (the word, then a colon, at the start of the item) name a
component and the fact that is still missing. They are allowed in the source
repository. `tools/check_notices_open.py` runs in CI and in a release check;
it blocks a release or a closed build while any remain, and never blocks a
source pull request. WebUtils has no closed build.

* OPEN: pdfmake 0.3.11 and docx 9.11.0: the nested packages listed above come from the npm dependency tree and from reading the bundle files for names. They were not matched against every module in the minified files, so a nested package may still be missing from the table (Grant or counsel).
* OPEN: @swc/helpers 0.5.24 in pdfmake 0.3.11: fontkit 2.0.4 declares it and the bundle holds swc-style helper functions (`_define_property`, `_inherits`), but the bundle does not name the package or a version, so it is listed on that basis only (Grant or counsel).
* OPEN: brotli 1.3.3: the package declares MIT but no MIT text with a copyright line exists in the package or its repository. The decoder files carry the Google Apache-2.0 header, which is shipped (Grant or counsel).
