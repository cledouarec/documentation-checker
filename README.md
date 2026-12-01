# Documentation Checker

Compare and audit PDF and HTML documentation.

- `compare` checks that a documentation moved to another generator, such as
  Sphinx to MkDocs or LaTeX to another toolchain, lost or altered nothing:
  sections and paragraphs, numbers, negations and words, accents and
  encodings, headings, tables, code and lists, links and images. Layout
  differences are ignored.
- `audit` checks a single build, without a reference: links, structure,
  accessibility, image quality, and the spelling, typography and style of
  French and English text.
- `extract` prints the blocks read from a document, to understand a finding
  or to tune the reading of an HTML build.

Each command reads an HTML build, a single page or the directory of a
generated site, or a PDF document. `compare` takes two inputs of the same
format: an HTML build cannot be compared with a PDF.

## Installation

documentation-checker needs Python 3.14 or later. Install it from PyPI with
[uv](https://docs.astral.sh/uv/), or with `pipx install` or `pip install`:

```bash
uv tool install documentation-checker
```

The optional `pdf-tables` extra reads the ruled tables of PDF documents, as
described in [PDF tables](#pdf-tables):

```bash
uv tool install "documentation-checker[pdf-tables]"
```

The development version installs from the repository:

```bash
uv tool install git+https://github.com/cledouarec/documentation-checker
```

## Usage

```bash
# Compare a reference build with its new version
documentation-checker compare docs/_build/html site/
documentation-checker compare old.pdf new.pdf -o report

# Audit a single build
documentation-checker audit site/
documentation-checker audit manual.pdf --profile print --checks structure,a11y

# Print the blocks read from a document
documentation-checker extract site/
```

`compare` and `audit` print a summary and write two reports in the output
directory:

- `report.html`, a single file to open in a browser, without network
  access, with filters by severity, category and rule, a search box and the
  texts side by side. The findings on images show thumbnails, except for
  SVGs.
- `report.md`, with the findings by severity, then by category, and the
  thumbnails of the images in `report_assets/`, next to it.

### Options

| Option | `compare` | `audit` | `extract` | Description |
|---|:---:|:---:|:---:|---|
| `-o`, `--output DIR` | ✓ | ✓ | | Directory of the reports, `documentation-checker-report` by default |
| `--format LIST` | ✓ | ✓ | | Reports to write: `html`, `md`, or `html,md`, the default |
| `--min-severity LEVEL` | ✓ | ✓ | | Lowest severity reported: `info`, the default, `minor`, `major` or `critical` |
| `--disable RULE` | ✓ | ✓ | | Disable a rule, or the rules that a pattern such as `text.*` matches |
| `--words FILE` | ✓ | ✓ | | Personal words that the dictionaries should know, as described in [Text checks](#text-checks) |
| `--screenshots` | ✓ | ✓ | | Show the findings of PDF documents on their pages, as described in [Screenshots](#screenshots) |
| `--ignore-moves` | ✓ | | | Do not report blocks that only changed place |
| `--checks LIST` | | ✓ | | Families of checks to run: `structure`, `a11y`, `images` and `text`, all by default |
| `--profile PROFILE` | | ✓ | | Resolution expected of the images of a PDF: `screen`, the default, or `print` |
| `--emit-wordlist FILE` | | ✓ | | Write the words that the dictionaries do not know to `FILE`, one per line |
| `-c`, `--config FILE` | ✓ | ✓ | ✓ | Configuration file, as described in [Configuration](#configuration) |
| `--lang LANG` | ✓ | ✓ | ✓ | Language of the documentation: `auto`, the default, `fr` or `en` |
| `--content-selector CSS` | ✓ | ✓ | ✓ | CSS selector of the content of each HTML page, as described in [HTML](#html) |
| `--exclude GLOB` | ✓ | ✓ | ✓ | Skip the pages of a site that match a pattern |
| `--no-images` | ✓ | ✓ | ✓ | Leave the images out |
| `--pdf-tables` | ✓ | ✓ | ✓ | Read the ruled tables of PDF documents as tables, with the `pdf-tables` extra |

`--disable`, `--exclude` and `--words` can be repeated.

### Findings

Each finding has a rule, such as `text.typo`, a severity, `critical`,
`major`, `minor` or `info`, and an identifier, shown in the reports. The
rules are listed in [Compare rules](#compare-rules) and
[Audit rules](#audit-rules).

When five findings or more of one rule make the same change, such as the
same lost accent or the same missing block, they are reported as one group,
which has its own identifier. Moved, split or merged blocks and missing
sections are never grouped.

The configuration can disable rules, change their severity and ignore
findings or groups by their identifier, as described in
[Configuration](#configuration).

### Screenshots

`--screenshots`, or `screenshots = true` in `[general]`, shows the findings
of PDF documents on their pages, in both reports:

- under each finding, a zoom on the lines that it marks, with about two
  lines around them: `compare` shows the reference and the new document side
  by side, `audit` the document;
- after the findings, a Pages section shows each page that the findings
  point at, whole, with their marks and a link to each of them. `compare`
  shows each page of the reference beside the page of the new document that
  matches it.

The changed words are tinted in red in the reference and in green in the new
document, the text that an `audit` finding points at in yellow, and a block
that moved or changed its kind in blue. HTML builds, the findings on images
and those on a whole page or document get no screenshot.

The screenshots are inline in `report.html` and written in `report_assets/`
for `report.md`, which makes the reports large when there are many findings:
`report.html` grows from 8 MB to 524 MB for the 7,004 findings of the PGF
manual and its copy. `screenshots_max` in `[general]` limits the screenshots
to that number of findings, the first ones in the order of the reports.

## Compare

`compare` pairs the blocks of the two documents, such as headings,
paragraphs, list items, tables and code, then compares the text, the kind
and the links of each pair, and the images. It leaves out what a generator
decides on its own:

- the layout: pagination, columns, fonts, line-end hyphenation and
  typographic quotes, and the running headers, footers and page numbers of
  PDF documents;
- the numbers of the headings, chapter labels such as "Chapter 3" and the
  labels of captions such as "Figure 3:", so that renumbered headings and
  figures give no finding;
- default admonition titles, such as "Note" or "Remarque", that one
  generator writes and another does not;
- icons, emoji, spacers, and the images repeated on many pages, such as a
  logo.

The reports count the numbers, labels and images left out under
"Normalized differences".

### Compare rules

| Rule | Severity | Reports |
|---|---|---|
| `section.missing` | critical | A section of the reference missing whole, its heading and every block under it, in one finding |
| `block.missing` | critical | A block of the reference that has no counterpart in the new document |
| `block.added` | minor | A block of the new document that has no counterpart in the reference |
| `block.moved` | info | A block found at another place; `--ignore-moves` leaves them out |
| `block.split_merged` | info | A block split in several, or blocks merged in one |
| `text.encoding_issue` | critical | A broken encoding in the new text: `�`, a private use character, or mojibake such as `cafÃ©` |
| `text.number_changed` | critical | A number whose value changed, such as `3.14` → `3.12` |
| `text.negation_changed` | critical | A negation added or removed, such as `not`, `never`, `pas` or `sans` |
| `text.ligature_lost` | major | The letters of a ligature lost, such as `efficient` → `e cient` |
| `text.accent_lost` | major | Accents lost, such as `café` → `cafe` |
| `text.accent_changed` | minor | Accents changed, such as `événement` → `évènement` |
| `text.typo` | major | A word replaced by a close one that the dictionaries do not know, such as `configuration` → `configuraton` |
| `text.word_replaced` | major | A word replaced by a close one that the dictionaries know, such as `form` → `from` |
| `text.typo_fixed` | info | A misspelled word corrected, such as `recieve` → `receive` |
| `text.modality_changed` | major | A modal word replaced by another, such as `must` → `may` or `obligatoire` → `facultatif` |
| `text.words_missing` | major, minor for one or two words | Words removed from a block |
| `text.words_added` | minor | Words added to a block |
| `text.modified` | major, minor for one or two words | Any other change of the text |
| `text.case_changed` | minor | A change of case only, such as `Install` → `install` |
| `text.punctuation_changed` | info | A change of punctuation only |
| `text.number_format` | info | A number written another way with the same value, such as `1,000` → `1000` |
| `structure.heading_lost` | major | A heading that became text |
| `structure.table_lost` | major | A table that became text |
| `structure.code_lost` | major | A code block that became text |
| `structure.list_lost` | minor | The items of a list that became text, in one finding per list |
| `structure.kind_changed` | info | Any other change of kind, such as a paragraph that became a heading |
| `structure.heading_level` | minor | A heading whose level changed against the other headings: when every heading moves down one level, nothing is reported |
| `link.broken` | critical | A link that worked in the reference and leads nowhere in the new document |
| `link.lost` | major | A link of the reference that its new block no longer has |
| `link.target_changed` | major | A link that leads to another section or file than in the reference |
| `image.missing` | critical | An image of the reference that has no counterpart in the new document |
| `image.added` | minor | An image of the new document that has no counterpart in the reference |
| `image.replaced` | major | An image replaced by another one with the same caption, alternative text, file name or place |
| `image.degraded` | major, critical when the resolution falls below 0.4 | A worse image: resolution below 0.7 of the reference, SSIM below 0.90, sharpness below 0.6, JPEG quality down by 20 or more, or colors or transparency lost |
| `image.reencoded` | info | An image encoded again without such a loss |
| `image.rasterized` | minor | A vector figure or an SVG that became a raster image |
| `image.vectorized` | info | A raster image that became a vector figure or an SVG |
| `image.alt_lost` | minor | An HTML image that lost its alternative text |

A word replaced by a close one, one letter apart, or two for a word of more
than four letters, is a typo, a word replaced or a typo fixed. In the prose
of French and English documents, the dictionaries and the personal words
tell them apart, as described in [Text checks](#text-checks). In code, a new
word that the reference uses elsewhere is a word replaced, and any other is
a typo.

Between two PDF documents, the kinds of the blocks are guessed from the
layout: the `structure.*` findings are then infos, except for the headings
of the outline (bookmarks).

Only the links of HTML builds are compared, by the section that they lead
to rather than by their URL, so that `api/foo.html` and `api/foo/` are the
same page. `audit` checks the links of a whole site.

The images are paired by their content, then by their caption, alternative
text, file name or place. A raster image is judged on its pixels, and an SVG
on its source, then on its texts. In a PDF, the images are its raster images
and its vector figures, whose labels leave the compared text. Between two
PDF documents, a lower resolution is not reported while the new image keeps
300 DPI or more. External images are never fetched.

## Audit

`audit` checks a single build. `--checks` selects the families of checks:
`structure`, for the headings, references, captions, pages and links,
`a11y`, for the accessibility, `images`, and `text`, for the spelling, the
typography and the style. `--no-images` leaves out the `images` family, and
the alternative texts of HTML images with it. No audit rule is critical by
default.

In HTML, the checks read the content of each page, as `compare` does, and
each internal link is checked against the files of the site and the anchors
of its target page. In a PDF, the sections are those of the outline
(bookmarks); skipped heading levels, alternative texts and table headers are
read from the tags, and each link must lead to a page of the document or to
a file next to it. External links are never checked: the audit needs no
network access.

### Audit rules

The thresholds named in the table, such as `heavy_minor`, are set in
`[thresholds.audit]`, as described in [Configuration](#configuration).

| Rule | Family | Severity | Reports |
|---|---|---|---|
| `structure.heading_skipped` | structure | minor | A heading more than one level deeper than the heading before it, in HTML or in the tags of a PDF |
| `structure.empty_section` | structure | minor | A heading followed by a heading of its level or above, or by the end of its page, with no content between them |
| `structure.duplicate_heading` | structure | minor | Two sibling headings with the same title, case ignored |
| `structure.unresolved_reference` | structure | major | A lone `??` or `[?]`; in HTML, also a literal `[text][label]` or a Sphinx or docutils reference without a target |
| `structure.figure_caption` | structure | info | A figure without a caption, in a document that captions at least one figure |
| `structure.table_caption` | structure | info | A table without a caption, in a document that captions at least one table |
| `structure.orphan_page` | structure | minor | A page of a site, other than the first one, that no other page links to |
| `link.page_missing` | structure | major | An internal link to a page that does not exist |
| `link.anchor_missing` | structure | major | An internal link to an anchor that its page does not have |
| `link.file_missing` | structure | major | A link to a file of the site, or to a local file from a PDF, that does not exist |
| `link.destination_invalid` | structure | major | A link of a PDF that leads to no page of the document, or that has neither a destination nor an action |
| `a11y.alt_missing` | a11y | major | An HTML image without `alt` nor `aria-label`, or a figure of the tags of a PDF without `/Alt` nor `/ActualText` |
| `a11y.alt_filename` | a11y | minor | An alternative text that is a file name, such as `_images/setup.png` |
| `a11y.svg_title` | a11y | minor | An inline SVG without a `title` nor an `aria-label` |
| `a11y.lang_missing` | a11y | major | An HTML page or a PDF that does not declare its language as a language tag, such as `en-US` |
| `a11y.lang_mismatch` | a11y | minor | A document that declares French or English but whose text plainly reads as the other language |
| `a11y.table_headers` | a11y | minor | A table without a header cell, in HTML or in the tags of a PDF; layout tables are left out |
| `a11y.pdf_untagged` | a11y | major | A PDF without tags (structure tree) |
| `a11y.title_missing` | a11y | minor | An HTML page without a title, or a PDF without a title in its metadata |
| `a11y.unmapped_chars` | a11y | minor, major from `unmapped_major` of the characters | Characters of a PDF without a Unicode mapping, in one finding for the document |
| `a11y.scanned_page` | a11y | major | A page of a PDF that is an image without text |
| `a11y.link_empty` | a11y | major | An HTML link without text, label or named image |
| `a11y.link_text` | a11y | minor | A link whose text does not tell where it leads, such as "click here" or "lire la suite" |
| `image.broken` | images | major | An image whose file is missing or outside the site, or that cannot be decoded |
| `image.heavy` | images | minor, major beyond `heavy_major` | An image file of more than `heavy_minor` bytes |
| `image.low_dpi` | images | minor, major below `dpi_major` (`print_dpi_major`) | A raster image of a PDF whose resolution is below `dpi_minor` (`print_dpi_minor` with the `print` profile) |
| `image.upscaled` | images | minor | An HTML image that its `width` and `height` show more than `upscale` times its size |
| `image.jpeg_quality` | images | minor, major below `jpeg_quality_major` | A JPEG whose estimated quality is below `jpeg_quality_minor` |
| `image.blurry` | images | minor | A raster image whose sharpness is below `blur` |
| `image.blocky` | images | minor | A raster image that shows the 8x8 blocks of a strong JPEG compression, such as a JPEG saved again as PNG |
| `image.pixelated` | images | minor | A raster image enlarged without smoothing, whose rows and columns repeat |
| `image.photo_png` | images | info | A photograph stored as a PNG of 100 KiB or more, which a JPEG would hold in fewer bytes |
| `text.unknown_word` | text | minor | A word that the dictionaries do not know, that does not start with a capital, seen once or twice in the document |
| `text.unknown_name` | text | info | An unknown word that starts with a capital, seen once or twice: it may be a name |
| `text.jargon` | text | info | An unknown word seen 3 times or more in the document: its vocabulary |
| `text.space_missing` | text | minor | In French, no space before `;`, `:`, `!`, `?` or `»`, or after `«` |
| `text.space_breakable` | text | info | In French, in HTML, a space that can break the line at those places, where a non-breaking space is due |
| `text.space_before_punctuation` | text | minor | In English, a blank before `,`, `;`, `:`, `!` or `?` |
| `text.quotes` | text | info | French quoted with `"…"` or `“…”`, or English quoted with `«…»` |
| `text.ordinal` | text | minor | A misspelled ordinal, such as `2ème` for `2e`, `1ère` for `1re` or `21th` for `21st` |
| `text.unit_space` | text | minor | A number glued to its unit, such as `4GB`, `100ms` or, in French, `4Go` |
| `text.double_punctuation` | text | minor | Two marks of punctuation where one is meant, such as `,,`, `;;`, `!!`, `..` or `,.` |
| `text.repeated_word` | text | minor | A word of the dictionary written twice in a row, such as "the the" |
| `text.long_sentence` | text | minor, major beyond `long_sentence_major` | A sentence of more than `long_sentence_minor` words |
| `text.block_language` | text | info | A block that plainly reads as the other language: French in an English document, or English in a French one |

### Text checks

The `text` family checks the prose: the headings, paragraphs, list items,
tables, captions, quotes, admonitions and footnotes. It leaves out code
blocks, formulas, tables of contents and indexes, and, inside the prose, the
inline code, URLs, e-mail addresses, paths and options. Acronyms such as
`API`, words with a digit such as `x86` and words with a capital inside such
as `GitHub` are never spelled.

Each block is checked in the language of the document, given by `--lang` or
detected; a paragraph that plainly reads as the other language is checked
in that language and reported as `text.block_language`. A word that one
dictionary does not know is known when the other knows it, as technical
French quotes English words; British spellings are known in English. The
French dictionary is Grammalecte 7.7 "toutes variantes", which knows both
spellings of the 1990 reform; the English one is the en_US dictionary of
spylls. Both come with the package: nothing is downloaded.

The unknown words are counted over the whole document, and their findings
are grouped by word from two occurrences.

Personal words are words that the dictionaries should know, such as the
names of a product and of its commands, for `audit` and for `compare`. They
come from the `[spelling]` section of the configuration and from `--words`,
a UTF-8 file of one word per line, where blank lines and lines that start
with `#` are ignored. A personal word is known whatever its case.

The English dictionary misses many technical words, such as `namespace` or
`async`. `--emit-wordlist`, which needs the `text` family, writes the words
that the dictionaries do not know, whatever `--min-severity`, `--disable`
and `[ignore]`. The list holds the misspellings along with the vocabulary:
review it before passing it to `--words`.

```bash
documentation-checker audit site/ --emit-wordlist words.txt
# Fix the misspellings in the documentation, remove them from words.txt,
# keep the vocabulary, then:
documentation-checker audit site/ --words words.txt
```

## Configuration

The configuration is read from the file given by `--config`, else from
`documentation-checker.toml` in the current directory, else from the
`[tool.documentation-checker]` table of `pyproject.toml`. Every key is
optional. In this example, the values of `[general]`, `[pdf]` and
`[thresholds]` are the defaults:

```toml
[general]
lang = "auto"                 # or "fr" or "en"
min_severity = "info"         # or "minor", "major" or "critical"
output = "documentation-checker-report"  # relative to this file
formats = ["html", "md"]
images = true                 # extract and compare the images
checks = ["images", "structure", "a11y", "text"]  # families of the audit
profile = "screen"            # or "print": resolution expected of PDF images
screenshots = false           # show the findings of PDF documents on their pages
# screenshots_max = 200       # most findings with screenshots; all when absent

[html]
profile = "auto"              # or the name of a profile, such as "sphinx"
content_selector = "main article"
strip_selectors = [".last-updated"]
include = ["**/*.html", "**/*.htm"]
exclude = ["**/genindex.html", "**/search.html", "drafts/**"]
page_order = "auto"           # order of the navigation, or "path"

[pdf]
header_band = 0.08            # top share of each page searched for running headers
footer_band = 0.08            # bottom share searched for running footers
repeat_share = 0.3            # minimum share of the pages a header or footer is on
compare_toc = false           # also compare tables of contents and indexes
tables = false                # read ruled tables as tables (pdf-tables extra)

[thresholds.compare]
match = 0.6                   # minimum similarity to pair two blocks in place
moved_match = 0.8             # minimum similarity to pair a moved block

[thresholds.audit]
dpi_major = 96                # screen profile: major below, in dots per inch
dpi_minor = 150               # screen profile: minor below
print_dpi_major = 150         # print profile: major below
print_dpi_minor = 300         # print profile: minor below
heavy_minor = 1_000_000       # image file, in bytes: minor beyond
heavy_major = 3_000_000       # image file, in bytes: major beyond
jpeg_quality_minor = 50       # estimated JPEG quality: minor below
jpeg_quality_major = 25       # estimated JPEG quality: major below
upscale = 1.1                 # shown size over image size: upscaled beyond
blur = 0.10                   # sharpness: blurry below
blockiness = 2.0              # JPEG blocks: blocky from
unmapped_major = 0.01         # share of unmapped PDF characters: major from
long_sentence_minor = 40      # words in a sentence: minor beyond
long_sentence_major = 60      # words in a sentence: major beyond

[spelling]
words = ["kubectl", "Orbit"]  # personal words
files = ["words.txt"]         # files of personal words, relative to this file

[ignore]
patterns = ['Last updated on \S+']  # regular expressions left out of the compared texts
rules = ["block.moved", "link.*"]   # rules to disable, as with --disable
findings = ["be1135e70f67"]         # identifiers of findings or groups

[severity]
"block.added" = "info"
"structure.kind_changed" = "minor"
```

The options of the command line override the configuration, but
`--exclude`, `--disable` and `--words` add to it. Setting `exclude` replaces
the default patterns, which leave out generated pages and folders such as
`genindex.html`, `search.html`, `404.html`, `_static/` and `_sources/`.
`[ignore] patterns` apply to `compare` only. An ignored group stays ignored
when fewer than five of its findings are left, after a partial fix for
instance. An unknown key or rule, or an invalid value, stops the command with
exit code 2.

## Inputs

### HTML

An HTML build is a single page or the directory of a generated site, whose
pages are its `.html` and `.htm` files, but those that `exclude` and
`--exclude` leave out. The pages are read in the order of the navigation of
`index.html`, then in the order of their paths; `page_order = "path"`
follows the paths only.

Each page is read with the profile of its generator, which tells where its
content is and what to leave out of it. The profile is detected from the
markup of each page, as the first of these that matches:

| Profile | Generator | Left out of the content |
|---|---|---|
| `sphinx-rtd` | Sphinx with the Read the Docs theme, MkDocs with the `readthedocs` theme | previous and next buttons |
| `sphinx-pydata` | Sphinx with the PyData theme | previous and next links |
| `mkdocs-material` | Material for MkDocs | edit button, source file dates, feedback, tags, copy buttons |
| `sphinx` | Sphinx with another theme, such as Alabaster | edit link, related links, sidebar |
| `docusaurus` | Docusaurus | tables of contents, page footer, version badge |
| `vitepress` | VitePress | language labels of the code blocks |
| `antora` | Antora | toolbar, table of contents |
| `docsy` | Hugo with the Docsy theme | date of the last change, section index, feedback |
| `texinfo` | texinfo (`makeinfo --html`, `texi2any`) | navigation panels, menus, tables of contents, indexes, `¶` links |
| `tex4ht` | tex4ht (`make4ht`, `htlatex`) | navigation links, table of contents |
| `generic` | any other, such as Quarto, mdBook, Hugo, Jekyll, pandoc or MkDocs with its default theme | nothing more |

Every profile leaves out the scripts, styles, buttons, `nav` elements,
hidden elements, toctrees, permalinks of the headings, line numbers and
footnote back-links. The `generic` profile reads the first `main`,
`[role=main]`, `article`, `#content` or `div.content` element.

When a page is not read as it should be, `extract` shows its blocks. Then
set `--content-selector`, or `content_selector` in `[html]`, to the CSS
selector of the content, `strip_selectors` to more elements to leave out, or
`profile` to force a profile on every page.

### PDF

PDF documents are compared on their text and their images. Running headers,
footers and page numbers are left out, and so are line-end hyphenation,
columns and page breaks: a paragraph split across two pages is read as one.
Text set at an angle, such as a diagonal watermark, is left out with a
warning. Scanned pages are not read, as there is no OCR. Tables of contents
and indexes are only compared with `compare_toc = true` in `[pdf]`. The
reports link to the pages, such as `manual.pdf#page=12`.

A PDF does not say where its paragraphs, headings, lists and tables are:
they are guessed from the layout, and the headings come from the outline
(bookmarks) when there is one. Tables are read as text, row by row or column
by column, unless the `pdf-tables` extra reads them.

#### PDF tables

The optional `pdf-tables` extra installs pdfplumber to read the ruled tables
of PDF documents. It is used only when asked for, with `--pdf-tables` or
`tables = true` in `[pdf]`, and then for both documents of a comparison.
Asking for it without the extra is a configuration error.

```bash
documentation-checker compare old.pdf new.pdf --pdf-tables
```

A table whose cells are all bordered by rules becomes one `table` block, one
line per row, the cells separated by ` | `, as in HTML. A table continued on
the next page is joined to its start, without the header row that it
repeats. Tables without rules, such as booktabs tables, tables with merged
cells or of fewer than two rows or columns, and tables whose text differs
from the text of the page stay text. Each page is read a second time, in a
separate process with limits: about 40 ms more per page.

## Known limits

PDF documents:

- Paragraphs are told apart by the space between them or by the indent of
  their first line. Without either, consecutive paragraphs are read as one.
  A caption with no space before the next paragraph, as LibreOffice sets
  it, is read with that paragraph.
- Running headers and footers are looked for in the top and bottom 8 % of
  each page, `header_band` and `footer_band`, and on the first and last
  lines up to 20 %. The running header of a LaTeX `book`, which sets the
  page number and the title on one line, may stay in the text when it sits
  beyond the bands: against a PDF of another generator, the paragraph that
  it joins is then reported missing on each page. Raise the bands then, or
  lower them when body text close to the edge disappears.
- Footnote markers are joined to the word before them: two generators that
  number footnotes differently give findings.
- A vector figure drawn as one form in one PDF and as loose shapes in the
  other, as Ghostscript or LibreOffice may draw it, may be reported missing
  or replaced, and its labels as text added or missing.
- The links and the alternative texts of the images of PDF documents are
  not compared; `audit` checks them.
- The tags of an AES-encrypted PDF are only read when the `cryptography`
  package, which the `pdf-tables` extra installs, or `pycryptodome` is
  installed.
- A missing space before `;`, `!` and `?` is not reported, as the thin
  space that LaTeX sets there in French is lost in the extraction.
- A crafted PDF can make PDFium, which reads PDF documents, spend gigabytes
  of memory or many seconds on one page.
- A screenshot shows one page: the part of a block on another page is left
  out, and when one document lays out a page of the other over two pages,
  only one of them is shown beside it.
- When the changed words of a block are not found on its page, as in a
  table that PDFium reads column by column, the screenshot frames the block
  instead.

HTML builds:

- A page of more than 100 MB is not read: the command stops with exit
  code 3. Leave the page out with `--exclude`.
- texinfo declares the language of its pages on `body`: `audit` reports
  each page with `a11y.lang_missing`.
- An image enlarged by CSS is not reported as upscaled: only its `width`
  and `height` attributes count.

Both:

- The pairing of the blocks stops at a work limit, which grows with the
  size of the documents. Two very different or highly repetitive documents
  can reach it: the blocks left are then compared by identical text only,
  with a warning.
- The copies of an image used several times are paired in their order:
  when one copy is removed, the finding may name another one.
- A misspelled word at the start of a sentence has a capital: it is
  reported as a possible name, `text.unknown_name`, an info. No correction
  is ever suggested.
- Only French and English have dictionaries. When more than 25 % of the
  spelled words of a document are unknown, as when it is checked in the
  wrong language, the findings that depend on the language are left out,
  with a warning. So are the spelling findings of a block of 20 words or
  more, more than half of them unknown, such as placeholder text.
- A lone `??` is taken for an unresolved reference, even when it is quoted.

## Performance

| Run | Time | Peak memory |
|---|---|---|
| `extract` of the PGF manual (PDF, 1,323 pages) | 35 s | 170 MB |
| `audit` of the PGF manual | 41 s | 380 MB |
| `compare` of the PGF manual and a copy | 43 s | 470 MB |
| `compare --screenshots` of the PGF manual and a copy | 100 s | 1.1 GB |
| `audit` of the git manual (HTML, 259 pages) | 8.1 s | 280 MB |
| `compare` of the git manual and an edited copy | 4.9 s | 520 MB |

These figures were measured with Python 3.14 on a laptop with an Intel Core
Ultra 7 265U processor and 64 GB of memory. The PGF manual is the
`pgfmanual.pdf` of TeX Live, compared with a copy that Ghostscript wrote
again. The git manual is the HTML of `/usr/share/doc/git`, compared with a
copy where one paragraph in ten is removed and one in seven has a typo.
`compare` reads its two inputs in two processes when each has 1 MB or more:
faster, but with more memory. The time of each stage is given in
[CONTRIBUTING.md](CONTRIBUTING.md#measuring-performance).

## Exit codes

| Code | Meaning |
|---|---|
| 0 | The run succeeded, with or without findings |
| 2 | Invalid option or configuration |
| 3 | Unreadable or unsupported input |

## License

documentation-checker is released under the Apache License 2.0 (see
[LICENSE](LICENSE)). The French dictionary bundled in the package, from
Grammalecte, is released under the Mozilla Public License 2.0. The licences of
the dependencies are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Contribution

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
