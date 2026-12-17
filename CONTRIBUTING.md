# Contributing

Thank you for improving the atlas. Every addition keeps the same promise: what the atlas says is checked, what it shows runs, and nothing presented as evidence is invented.

## Add a format

1. **Describe it** in `data/formats.json`: its data structure, the question it answers, when to use and avoid it, the input columns, at least two pitfalls and two caption checks, the fields where it is common, related formats, method sources and its physical size in millimetres.
2. **Make example data** in `scripts/make_library_data.py` with a fixed seed, then run `python3 scripts/make_library_data.py`. Example data must be synthetic and must not imitate a real study's results.
3. **Write `library/<id>/plot.py` and `plot.R`** from an existing template, so that the settings block, the shared style and the export stay the same. Both scripts should:
   - read the example files by name, so that replacing them is enough to use real data;
   - stop with a clear message when the data break an assumption of the format;
   - use the shared palette (Okabe–Ito: `#0072B2`, `#E69F00`, `#009E73`, `#56B4E9`, `#D55E00`, `#CC79A7`), with at most four categories where any two marks can touch and six in stacks and lines, and with shape or labels as well as colour;
   - write `output/<id>.pdf` and a 600-dpi `output/<id>.png` at the stated size, and from Python also `output/<id>.svg`.
4. **Run it**: `python scripts/run_library.py <id>`. It runs both scripts, checks the exports and writes `preview.svg`. Look at both PNGs (`--review=DIR` copies them) before you commit.
5. **Regenerate the documents**: `python3 scripts/build_docs.py`. This writes the folder README and updates the library index and the skill's format index.
6. **Link recipes** that build on the format by adding its id to their `formats` lists in `data/catalogue.json`.
7. **Add a planner goal** in `website/planner.js`. Pick one of this format’s `related` formats as the default comparison. Use a distinct goal within its data structure. Caption prompts come from `caption` in the format record.
8. **Check the download.** List each input in `files` and direct package dependencies in `requires`. The build publishes only declared inputs with the two scripts, preview, guide and licence files. Run `python3 scripts/build_docs.py` again after any changes to the records.

## Add or change a recipe

Edit `data/catalogue.json`. Choose the evidence label honestly:

- `direct`: a cited figure or method uses the encoding, at the stated locator;
- `adaptation`: a cited source motivates the recipe, which extends it;
- `proposal`: no inspected example is claimed.

Recipes are biology-led today. Recipes for other fields are welcome; describe their scope in the family name.

## Add a reference

Add it to `data/references.json` only after checking it:

- resolve the DOI and confirm the authors, year, title and journal;
- state what the source supports in `lesson`, at the level you actually checked: title, abstract or full text;
- record that level in `verification`, with the date.

Never cite a claim you have not seen in the source. Method papers take `M` identifiers; study papers take `R`.

## Change a guide

The guide pages are rendered from `skills/<name>/`. Edit the Markdown there, keep each `SKILL.md` front matter `name` equal to its folder name, and keep reference links relative (`references/<file>.md`). Follow the writing skill's house rules: claims need evidence, headings stay short, and dashes and quotation marks are used sparingly.

## Before you open a pull request

```bash
python3 scripts/build_docs.py --check
python3 scripts/build_site.py && python3 scripts/check_site.py
npm test
python scripts/run_library.py          # if you touched library/ or scripts/make_library_data.py
```

Describe what you checked and how. If something could not be verified, say so; an honest gap is better than an unsupported claim.

## Licence of contributions

By contributing, you agree that your code is released under the [MIT License](LICENSE) and your text, data and images under [CC BY 4.0](LICENSE-CONTENT.md). New templates start with the same two-line SPDX header as the existing ones.
