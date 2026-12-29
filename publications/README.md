# Publications: Markdown sources

The Markdown files in `src/` are the source of the working group's publications.
The Word files in `docs/assets/publications/` are built from them. Edit the
Markdown, not the Word files: a change made only in Word is lost at the next build.

## Layout

| Path | Contents |
|---|---|
| `src/*.md` | One Markdown file per publication |
| `src/media/<short>/` | The images of each publication |
| `templates/reference.docx` | The Word template. Its styles, page size and margins are used for every publication |
| `links.lua` | Rewrites relative links to a tag or branch on GitHub, and marks landscape pages |
| `postprocess.py` | Applies the house layout to the Word file that pandoc builds |
| `build.sh` | Builds the Word files |
| `add_links.py` | Turns file and folder names written as inline code into links, at their first mention in each chapter |
| `convert.py`, `compare.py` | Tools for the one-off move from Word to Markdown |
| `_build/` | Local output and comparison files. Not committed |

## Building

From the repository root:

```
bash publications/build.sh
```

The build needs pandoc 3.12.1 or later and Python 3. Older versions write a different file from the same source
(checked with 3.12.1 to 3.15, 28 December 2026). By default the links point to
the `main` branch, because Release 1 is not tagged yet. When the publications are
issued and the repository is tagged (decision 0027), change the default in
`build.sh` and `links.lua` to `release-1` and rebuild. To build against another tag
once, set `CBOM_TAG`, for example `CBOM_TAG=release-1 bash publications/build.sh`.
To write the output
somewhere other than `docs/assets/publications/`, set `OUT`.

The build is reproducible. Building an unchanged source gives a Word file with the
same contents. The bytes can still differ, because another version of Python can
compress the file differently. Commit only the Word files whose source changed.
The document's created and modified dates are taken from the draft date in its
header line, for example "Working Draft 0.1 · Nov 26, 2026". Change that date
when you issue a new draft.

## Writing rules for the sources

- **Links to files in this repository** are written as relative paths from
  `src/`, for example `[validate_cbom.py](../../docs/methodology/validate_cbom.py)`.
  The build turns them into links to `main` for now, and to the tagged release once
  Release 1 is issued, so that a reader then sees the version that the publication
  describes. Write folders with a trailing `/`:
  the build then uses GitHub's folder view. Links to other sites are written in full.
- **Checking the links.** `tests/check-publication-links.py` checks that every
  relative link points to a file or folder that exists. It runs with the profile
  tests. In the GitHub workflow it also runs with `--online`, which requests every
  external link.
- **Code.** Technical terms use inline code (backticks), which the build turns into
  the `Code Char` style. Code blocks use three backticks and become the `Code` style.
- **Table column widths** are set by the number of dashes in each column of the
  separator row under the table header. The dashes in a row add up to about 100,
  so each count is a percentage of the text width.
- **Wide tables.** Put `<!-- landscape -->` before the part that needs landscape pages, and
  `<!-- portrait -->` after it, each on a line of its own. Do not leave out the second one.
- **Images** go in `src/media/<short>/`, with the size given after the image,
  for example `{width="6.0in"}`.
- **Straight quotation marks** are kept as they are. The build does not turn
  them into curly quotation marks, because the originals use straight ones.

## Move from Word to Markdown

Each publication is converted with `convert.py`, rebuilt, and checked with
`compare.py` against the original Word file. A publication is switched to its
Markdown source only when the comparison shows the same paragraphs, styles,
tables, images, emphasis and links.

| Document | Source | Status |
|---|---|---|
| Publication 1, Foundations | `src/publication-1-foundations.md` | Converted, checked |
| Publication 2, Profiles and conformance | `src/publication-2-profiles-and-conformance.md` | Converted, checked, 5 files linked |
| Publication 3, Applying the methodology | `src/publication-3-applying-the-methodology.md` | Converted, checked, 56 files linked |
| Application domain: Operational technology | `src/domain-operational-technology.md` | Converted, checked, 3 files linked |
| Application domain: SaaS and cloud services | `src/domain-saas-and-cloud-services.md` | Converted, checked, 2 files linked |
| Application domain: Telecommunications | `src/domain-telecommunications.md` | Converted, checked, 2 folders linked |
| Application domain: Financial services | `src/domain-financial-services.md` | Working Draft 0.1, written in Markdown (26 November 2026). No Word original |
| Application domain: HSMs and key management | `src/domain-hsm-and-key-management.md` | Working Draft 0.1, written in Markdown (26 November 2026). No Word original |
| Application domain: Healthcare | `src/domain-healthcare.md` | Working Draft 0.1, written in Markdown (26 November 2026). No Word original |
| Application domain: Automotive | `src/domain-automotive.md` | Working Draft 0.1, written in Markdown (26 November 2026). No Word original |
| Application domain: Identity | `src/domain-identity.md` | Working Draft 0.1, written in Markdown (12 December 2026). No Word original |
| Application domain: Defence and national security | `src/domain-defence.md` | Working Draft 0.1, written in Markdown (12 December 2026). No Word original |
| Application domain: PKI and trust services | `src/domain-pki-and-trust-services.md` | Working Draft 0.1, written in Markdown (12 December 2026). No Word original |

"Checked" means that `compare.py` found the same paragraphs, paragraph styles,
tables, table rows, images, bold and italic text, inline code and code blocks as
in the original Word file. Adding the links changed no text. Since 26 November
2026 the Word files in `docs/assets/publications/` are built from the Markdown
sources.
