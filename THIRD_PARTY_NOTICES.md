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
* Apache-2.0: `@swc/helpers` (helper code bundled in pdfmake) and the Google
  Brotli decoder code inside `brotli`. The swc text, with its own copyright
  line, is `sbom/licenses/swc-helpers-0.5.24.txt`. The Google notice and text
  are in `sbom/licenses/brotli-1.3.3.txt`. The generic
  Apache-2.0 text, with no copyright holder named, is
  `sbom/licenses/apache-2.0.txt`. The swc repository has no NOTICE file at its
  root or in `packages/helpers`, so none ships. The brotli decoder has none.
* Dual licences: `dompurify` is MPL-2.0 or Apache-2.0 and is used under
  Apache-2.0. `jszip` is MIT or GPL-3.0-or-later and is used under MIT.
* BlueOak-1.0.0: `sax`. The text is `sbom/licenses/sax-1.8.1.txt`.
* `codemirror`: the cdnjs files labelled 6.65.7 are byte-for-byte the
  CodeMirror 5.65.7 files, checked for all 7 URLs the pages load. Only the
  version string in `codemirror.min.js` differs. The licence text is from the
  CodeMirror 5.65.7 npm package.
* `brotli`: MIT, JavaScript port by Devon Govett, with Google's Apache-2.0
  notice on its decoder. One entry names all 11 decoder files; see the Brotli
  decoder section below. The package declares MIT but ships no licence file;
  the copyright line is taken from its package author.

### Bundled modules

Bundled modules listed from the package's runtime dependency tree at version
X; a minified bundle cannot be matched module by module. Here X is pdfmake
0.3.11 and docx 9.11.0. The lists come from two sources, both in the table
below.

* The runtime dependency trees: a scratch `npm install` of each package at
  that version, `npm ls --all --omit=dev`, and a licence scan of the installed
  tree. Every package in both trees is MIT, ISC, BSD-3-Clause, Zlib or
  BlueOak-1.0.0 (or a dual licence used under MIT). None is in the avoid or
  no-licence class.
* The CDN files the pages actually load. `index.umd.cjs` (docx 9.11.0) is
  not minified: its `//#region node_modules/<package>/` comments name 45
  packages, plus the `@oxc-project/runtime` 0.152.0 and `rolldown` runtime
  helpers. Every one of them is in the table. `pdfmake.min.js` is minified and
  names few modules: its text names `core-js` 3.49.0 (in a licence URL and
  copyright line), and it contains the code of `events` and `file-saver`
  (the `EventEmitter` module and `saveAs`). All three are in the table. The
  node polyfill packages that docx's build adds (`events`, `util`,
  `stream-browserify` and the small packages they use) are MIT.

The docx file also names `base64-js` (version not stated) and holds a nested
copy of `readable-stream` at `stream-browserify/node_modules/readable-stream`.
Its module paths exist in 3.6.2 and not in 2.3.8, so it is not the 2.3.8
entry. Both are listed as `unverified` until identified, next to the versioned
entries from the dependency trees.

Where the build does not state a version, the table says `unverified`. The
licence text for such a component is from the current npm release of the
package, and the licence is the one the package declares. All of these are
MIT. `svg-to-pdfkit` is not in the pdfmake runtime tree: it is a build-time
dependency that pdfmake copies into its bundle, so it is listed from the
licence file shipped in the pdfmake package.

Licence comments the bundles themselves keep:

* `pdfmake.min.js`: `/*! pdfmake v0.3.11, @license MIT, @link http://pdfmake.org */`.
* `docx` `index.umd.cjs`, the JSZip header: "JSZip v3.10.2 ... (c) 2009-2016
  Stuart Knightley. Dual licenced under the MIT license or GPLv3. ... JSZip uses
  the library pako released under the MIT license". Used under MIT.
* `docx` `index.umd.cjs`, `/*! ieee754. BSD-3-Clause License. Feross
  Aboukhadijeh <https://feross.org/opensource> */`. Listed as `ieee754`.
* `docx` `index.umd.cjs`, `/*! The buffer module from node.js, for the
  browser. @author Feross Aboukhadijeh <https://feross.org> @license MIT */`.
  Listed as `buffer`.
* `docx` `index.umd.cjs`, `/*! http://mths.be/fromcodepoint v0.1.0 by
  @mathias */`. Listed as `String.fromCodePoint polyfill`.
* The jsDelivr package listings show no `*.LICENSE.txt` file next to either
  bundle. The files `build/pdfmake.min.js` and `index.umd.cjs` have no other
  licence comment.
* The versions of `buffer` and `ieee754` are not stated in the docx bundle.
  The texts are from `buffer` 6.0.3 and `ieee754` 1.2.1, which have the same
  licences as the bundled code.

### Where some licence texts came from

* `fontkit` 2.0.4: the npm package ships no licence file. The MIT text is from
  https://raw.githubusercontent.com/foliojs/fontkit/master/LICENSE.
* `isarray` 1.0.0: the npm package ships no licence file. The MIT text is from
  https://raw.githubusercontent.com/juliangruber/isarray/master/LICENSE.
* `buffer`: the LICENSE file of the npm package `buffer` 6.0.3. The docx
  bundle does not state its buffer version.
* `ieee754`: the LICENSE file of the npm package `ieee754` 1.2.1. The docx
  bundle does not state its ieee754 version.
* `String.fromCodePoint polyfill` 0.1.0: the exact text of the `v0.1.0` tag,
  https://raw.githubusercontent.com/mathiasbynens/String.fromCodePoint/v0.1.0/LICENSE-MIT.txt.

The same source is in each file under `sbom/licenses` (first line) and in the
`webutils:licence-source` property of the SBOM component.

### Brotli decoder (inside brotli 1.3.3, inside pdfmake)

One entry for the 11 decoder files in `dec/` of the brotli 1.3.3 package:
`bit_reader.js`, `context.js`, `decode.js`, `dictionary-browser.js`,
`dictionary-data.js`, `dictionary.bin.js`, `dictionary.js`, `huffman.js`,
`prefix.js`, `streams.js` and `transform.js`.

Copyright 2013 Google Inc. All Rights Reserved. Licensed under the Apache License, Version 2.0 (text: `sbom/licenses/brotli-1.3.3.txt`).

JavaScript port: Copyright (c) Devon Govett, MIT License (text: `sbom/licenses/brotli-1.3.3.txt`).

Seven files carry the Google header. huffman.js, dictionary.bin.js and the other two unheaded files are attributed the same way because they derive from the same Google code and dictionary.

The seven files with the header are `bit_reader.js`, `context.js`,
`decode.js`, `dictionary-data.js`, `dictionary.js`, `prefix.js` and
`transform.js`. The header, word for word:

```
Copyright 2013 Google Inc. All Rights Reserved.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

The minified `pdfmake.min.js` has no Google header, so it is kept here and in
`sbom/licenses/brotli-1.3.3.txt`. The brotli package declares MIT but ships no
licence file; the copyright line is taken from its package author. The SBOM
component keeps the declared licence (MIT) and records the Apache-2.0 notice as
evidence. WebUtils does not ship unminified source or source maps of this
decoder; if a release ever does, the headers stay in those copies.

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

### pako (inside docx and pdfmake)

pako 1.0.11 is MIT and Zlib for the parts ported from zlib; pako 0.2.9 (in pdfmake via unicode-trie) is MIT. Copyright (C) 2014-2017 by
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
| @noble/ciphers | 1.3.0 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| @noble/hashes | 1.8.2 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| @oxc-project/runtime | 0.152.0 | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| @swc/helpers | 0.5.24 | Apache-2.0 |  | inside pdfmake 0.3.11 (via fontkit; bundled helper code) |  |
| @types/node | 26.6.12 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| Adobe Core14 AFM font metrics | 1997 | LicenseRef-Adobe-Core14-AFM | LicenseRef-Adobe-Core14-AFM | inside pdfmake 0.3.11 (standard-fonts/Times.js and Courier.js) |  |
| available-typed-arrays | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| base64-js | 0.0.8 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| base64-js | 1.5.1 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| base64-js | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| brotli | 1.3.3 | MIT |  | inside pdfmake 0.3.11 (via fontkit) |  |
| browserify-zlib | 0.2.0 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| buffer | bundled in docx 9.11.0 | MIT |  | inside docx 9.11.0 (licence comment kept in the bundle) |  |
| call-bind | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| call-bind-apply-helpers | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| call-bound | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| clone | 2.1.2 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| codemirror | 6.65.7 | MIT |  | CDN | contentstudio, notes, static-page-generator, zip-workbench |
| core-js | 3.49.0 | MIT |  | inside pdfmake 0.3.11 (named in the CDN file pdfmake.min.js) |  |
| core-util-is | 1.0.3 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| define-data-property | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| dfa | 1.2.0 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| docx | 9.11.0 | MIT |  | CDN | markdown-documents |
| dompurify | 3.2.6 | MPL-2.0 OR Apache-2.0 | Apache-2.0 | CDN | contentstudio, notes |
| dunder-proto | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| es-define-property | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| es-errors | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| es-object-atoms | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| events | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| events | unverified | MIT |  | inside pdfmake 0.3.11 (named in the CDN file pdfmake.min.js) |  |
| fast-deep-equal | 3.1.5 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| fflate | 0.8.2 | MIT |  | CDN | notes, repo2prompt, zip-workbench |
| file-saver | unverified | MIT |  | inside pdfmake 0.3.11 (named in the CDN file pdfmake.min.js) |  |
| fontkit | 2.0.4 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| for-each | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| function-bind | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| get-intrinsic | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| get-proto | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| gopd | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| has-property-descriptors | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| has-symbols | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| has-tostringtag | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| hash.js | 1.1.7 | MIT |  | inside docx 9.11.0 |  |
| hasown | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| ieee754 | bundled in docx 9.11.0 | BSD-3-Clause |  | inside docx 9.11.0 (licence comment kept in the bundle) |  |
| immediate | 3.0.6 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| inherits | 2.0.4 | ISC |  | inside docx 9.11.0 (runtime dependency tree) |  |
| is-arguments | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| is-callable | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| is-generator-function | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| is-typed-array | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| isarray | 1.0.0 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| js-md5 | 0.8.3 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| jszip | 3.10.2 | MIT OR GPL-3.0-or-later | MIT | inside docx 9.11.0 |  |
| lie | 3.3.0 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| linebreak | 1.1.0 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| marked | 12.0.2 | MIT |  | CDN | contentstudio, notes, static-page-generator |
| marked | 18.1.1 | MIT |  | CDN | markdown-documents |
| math-intrinsics | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| minimalistic-assert | 1.0.1 | ISC |  | inside docx 9.11.0 (runtime dependency tree) |  |
| nanoid | 6.0.2 | MIT |  | inside docx 9.11.0 |  |
| pako | 0.2.9 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| pako | 1.0.11 | MIT AND Zlib |  | inside docx 9.11.0 (via jszip) and pdfmake 0.3.11 (via png-js) |  |
| pdfkit | 0.19.1 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| pdfmake | 0.3.11 | MIT |  | CDN | markdown-documents |
| png-js | 1.1.0 | MIT |  | inside pdfmake 0.3.11 (via pdfkit) |  |
| possible-typed-array-names | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| process-nextick-args | 2.0.1 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| readable-stream | 2.3.8 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| readable-stream | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| restructure | 3.0.2 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| Roboto | 3.014 | OFL-1.1 |  | inside pdfmake 0.3.11 (vfs_fonts.js) |  |
| rolldown | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| safe-buffer | 5.1.2 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| sax | 1.8.1 | BlueOak-1.0.0 |  | inside docx 9.11.0 (via xml-js) and pdfmake 0.3.11 (via xmldoc) |  |
| set-function-length | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| setimmediate | 1.0.5 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| stream-browserify | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| String.fromCodePoint polyfill | 0.1.0 | MIT |  | inside docx 9.11.0 (licence comment kept in the bundle) |  |
| string_decoder | 1.1.1 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| svg-to-pdfkit | b091ebd4e7b7d2310eb1003511cd5de480f7e0e1 | MIT |  | inside pdfmake 0.3.11 (build-time dependency, in the bundle) |  |
| tiny-inflate | 1.0.3 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| undici-types | 8.9.0 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| unicode-properties | 1.4.1 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| unicode-trie | 2.0.0 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |
| util | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| util-deprecate | 1.0.2 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| vite-plugin-node-polyfills | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| which-typed-array | unverified | MIT |  | inside docx 9.11.0 (named in the CDN file index.umd.cjs) |  |
| xml | 1.0.1 | MIT |  | inside docx 9.11.0 (runtime dependency tree) |  |
| xml-js | 1.6.11 | MIT |  | inside docx 9.11.0 |  |
| xmldoc | 2.0.3 | MIT |  | inside pdfmake 0.3.11 (runtime dependency tree) |  |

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

None.
