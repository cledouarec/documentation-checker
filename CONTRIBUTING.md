# Contribution guidelines

## Reporting issues

Report bugs and feature requests through the
[issue tracker](https://github.com/cledouarec/documentation-checker/issues).
Before opening a new issue, check that it has not already been reported.

Report security vulnerabilities privately, as described in
[SECURITY.md](SECURITY.md), never in a public issue.

## Pull requests

- Create a dedicated branch from `main`.
- Keep changes focused: one topic per pull request.
- Make sure `uv run pytest` and `uv run pre-commit run --all-files` pass
  before submitting.

## Commit Message Format

This project follows the
[Conventional Commits](https://www.conventionalcommits.org/) specification,
enforced by [Commitizen](https://commitizen-tools.github.io/commitizen/).

### Commit Message Header

```text
<type>(<scope>): <short summary>
```

#### Type

| Type       | Description                                        |
| ---------- | -------------------------------------------------- |
| `feat`     | A new feature                                      |
| `fix`      | A bug fix                                          |
| `docs`     | Documentation only changes                         |
| `style`    | Formatting changes without code meaning            |
| `refactor` | A change that neither fixes a bug nor adds a feature |
| `perf`     | A change that improves performance                 |
| `test`     | Adding or correcting tests                         |
| `build`    | Changes to the build system or dependencies        |
| `ci`       | Changes to CI configuration                        |
| `chore`    | Other changes that don't modify src or test files  |

### Updating the changelog

The changelog is generated automatically by Commitizen from the commit
history — do not edit it by hand.

When commits are pushed on `main`, a GitHub action opens or updates a pull
request which bumps the version and updates the changelog. Once this pull
request is merged, the new version is tagged, released on GitHub and
published on PyPI. The new version depends on the commit types:

- `feat`: minor version
- `fix`, `perf` and `refactor`: patch version
- breaking change: major version

## Developing

### Set up

Install [mise](https://mise.jdx.dev/), then from the repository root:

```bash
mise install                # installs Python 3.15 and uv
uv sync                     # creates .venv and installs all dependencies
uv run pre-commit install   # installs the git hooks, commit message check included
```

Run the test suite:

```bash
uv run pytest
```

### Measuring performance

`tools/benchmark.py` times the stages of a run and prints one line per
stage, with its seconds and the peak memory of the process so far:

```bash
uv run python tools/benchmark.py extract PATH [--no-images] [--pdf-tables] [--screenshots]
uv run python tools/benchmark.py audit PATH [--no-images] [--pdf-tables] [--screenshots] [-o DIR]
uv run python tools/benchmark.py compare REF NEW [--no-images] [--pdf-tables] [--screenshots] [-o DIR]
```

The stages are `extract` for `extract`; `extract (audit facts)`,
`structure`, `a11y`, `images`, `text` and `reports` for `audit`;
`extract ref`, `extract new`, `compare` and `reports` for `compare`. The
reports are written in `-o`, by default in a temporary folder that is
removed. With `--screenshots`, the extraction keeps where the blocks lie and
the `reports` stage takes the screenshots. The peak memory comes from
`resource.getrusage` and is shown only on POSIX systems; elsewhere the tool
prints `n/a`.

These are the figures that it measured on the documents and the computer
that the [Performance](README.md#performance) section of the README
describes, next to those of the `documentation-checker` command, which
reads the two inputs of `compare` in two processes:

| Run | Time | Peak memory |
|---|---|---|
| `extract` of the PGF manual (PDF, 1,323 pages) | 35 s | 170 MB |
| `audit` of the PGF manual | 41 s: extraction 37 s, text 3.6 s | 380 MB |
| `compare` of the PGF manual and its copy | 43 s; in one process 77 s: extraction 35 s and 36 s, comparison 2.9 s, reports 1.3 s | 470 MB; in one process 340 MB |
| `compare --screenshots` of the PGF manual and its copy | 100 s; in one process 132 s: extraction 38 s and 38 s, comparison 3.4 s, reports 53 s | 1.1 GB; in one process 1.0 GB |
| `audit` of the git manual (HTML, 259 pages) | 8.1 s: extraction 2.5 s, text 5.2 s | 280 MB |
| `audit` of the git manual four times (1,036 pages) | 28 s: extraction 10 s, text 17 s | 600 MB |
| `compare` of the git manual and its copy | 4.9 s; in one process 6.0 s: extraction 2.0 s and 1.9 s, comparison 1.5 s, reports 0.3 s | 520 MB; in one process 220 MB |

With `--screenshots`, the 7,004 findings of the PGF manual and its copy get
14,396 zooms, and the 2,372 pages that they point at are shown once each,
side by side in 1,187 rows: `report.html` grows from 8 MB to 524 MB, and
`report_assets/` holds 377 MB of them for `report.md`, 217 MB of zooms and
160 MB of pages. The screenshots stay in memory until both reports are
written, which makes most of the peak memory. Keeping where the blocks lie
costs the extraction no time and about 13 MB. PDFium renders each zoom, and
each page once, in one thread, and the screenshots are marked and encoded in
a thread for each processor.

`tests/test_benchmark.py` guards the scaling: a document four times larger
must cost at most eight times the processor time of extraction, audit and
comparison.
