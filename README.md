# Research Visualization Atlas

A library of scientific figure formats with runnable Python and R templates, and three guides that take a paper from its research question to its figures to its claims. It grew out of environmental microbiology and is organised by the structure of the data, so it works across STEM.

**[Open the atlas](https://skate-debug.github.io/microbial-visualization-atlas/)** · [Format library](library/README.md) · [Guides and AI skills](skills/README.md) · [Recipe catalogue](docs/visualization-catalogue.md)

The website is available in English and Simplified Chinese. Use the **EN / 中文** switch in the header. The choice is stored in the browser, and `?lang=zh-CN` opens the Chinese edition.

![Research Visualization Atlas: clear figures, claims that hold](website/assets/social-card.png)

**43 formats with Python and R templates · 116 biology recipes · 3 research guides · 46 sources**

## Start with your data

- [Compare ordination and a heatmap](https://skate-debug.github.io/microbial-visualization-atlas/?plan=ordination&compare=heatmap#planner) for a sample-by-feature table. Use ordination to compare samples and a heatmap to inspect individual features. Check the transformation and orientation required by each script.
- [Browse the library](https://skate-debug.github.io/microbial-visualization-atlas/#library) by field or data structure. The planner suggests one related alternative per goal. You can select any second format for comparison. Each preview uses its own synthetic example.
- Look up recipes citing [Nature](https://skate-debug.github.io/microbial-visualization-atlas/?journal=Nature#library), [Science](https://skate-debug.github.io/microbial-visualization-atlas/?journal=Science#library) or [Cell](https://skate-debug.github.io/microbial-visualization-atlas/?journal=Cell#library). These filters use exact journal names and include adaptations. Choose **Verified examples** to narrow the results to direct examples. The [reading room](https://skate-debug.github.io/microbial-visualization-atlas/#reading) accepts a DOI, author or topic.
- Open a format and choose **Draft a caption**. Missing details remain in brackets. Copy or download the draft before reloading. Caption text stays in page memory and is excluded from shared links.
- Bookmark formats and biology recipes together and export your shortlist as Markdown. Bookmarks stay in your browser when local storage is available.

## What is here

| Part | What it gives you | Where |
| --- | --- | --- |
| Format library | General figure formats grouped by the structure of the data: distributions, comparisons, relationships, composition, trees, networks, flows, time, maps, fields, spectra, images, genomes, many variables, sets, models and diagrams. Each has a Python template, an R template, synthetic example data and a preview drawn by the template. | [library/](library/README.md) |
| Biology recipes | 116 applied compositions from environmental microbiology. Each records its question, minimum data, a design tip, its main interpretation limit, an evidence label and references; 100 name the formats they are built from. | [docs/visualization-catalogue.md](docs/visualization-catalogue.md) |
| Guides | Academic assessment, research visualization and scientific writing, published on the site as readable guides with tickable final checklists. | [Assess](https://skate-debug.github.io/microbial-visualization-atlas/assess/) · [Visualize](https://skate-debug.github.io/microbial-visualization-atlas/visualize/) · [Write](https://skate-debug.github.io/microbial-visualization-atlas/write/) |
| AI skills | The same three guides as skill folders for Claude Code and other assistants that read `SKILL.md`. The visualization skill reads a format index generated from this library. | [skills/](skills/README.md) |
| Reading room | 46 sources: environmental studies with figure locations, and the method papers behind the formats, each marked with how far it was checked. | [docs/journal-atlas.md](docs/journal-atlas.md) |

The guides follow one workflow. **Assess** decides which question the data can carry and how new its answer is. **Visualize** chooses encodings from the shape of the data and builds compact, traceable figures. **Write** reports only what the project record or a verified source supports.

## Use a template

Choose **Download ZIP** in a format guide or [download the raincloud example](https://skate-debug.github.io/microbial-visualization-atlas/downloads/formats/raincloud.zip). Extract the folder and follow its README to install the packages for your chosen language. If you cloned the repository, run either script from its folder.

```bash
cd library/raincloud
python plot.py     # needs numpy and matplotlib
Rscript plot.R     # needs ggplot2
```

Each script writes `output/raincloud.pdf` and a 600-dpi PNG at a stated physical size; the Python script also writes an SVG with editable text. To use your own data, replace the example files with tables in the same shape (each folder README lists the columns) and edit the settings block at the top of the script. The scripts stop with a message when the data break an assumption of the format, such as shares that do not sum to 1 or flows that are not conserved.

All templates share one set of defaults: Okabe–Ito colours in an order validated for colour-blind separation, 7 pt text, one colour per habitat across every figure, and journal column widths.

## Use the guides with an AI assistant

```bash
cp -R skills/research-visualization ~/.claude/skills/
```

Copy any of the three folders into `~/.claude/skills/` for Claude Code, or into the skills folder of another assistant that reads `SKILL.md` files. Keep each folder whole so its references resolve. The site also offers each skill as a zip download.

## How the project fits together

| File | Holds |
| --- | --- |
| `data/formats.json` | The formats, the 17 data structures and the 8 fields |
| `data/catalogue.json` | The biology recipes; each recipe's `formats` lists the formats it builds on |
| `data/references.json` | Sources, with what each supports and how far it was checked |
| `data/site.json` | Name, addresses and the guide pages |
| `website/planner.js` | Reader goals and a related comparison for every format |
| `skills/` | The guide text; the site renders it, so the guide and the skill never differ |
| `library/<format>/` | `plot.py`, `plot.R`, example data and `preview.svg` |

From these records, `scripts/build_docs.py` writes the recipe catalogue, the reading list, every library README and the skill's format index. Edit the records, not the generated files.

## Build and check

The static build uses the standard library in Python 3.10 or later. The JavaScript tests run with Node.js and npm without an install step. The template runner uses a fresh temporary directory per script so it leaves existing output folders intact.

```bash
python3 scripts/build_docs.py      # regenerate Markdown from data/ (add --check to verify)
python3 scripts/build_site.py      # build dist/ and validate every cross-reference
python3 scripts/check_site.py      # pages, links, anchors, assets and all ZIP downloads
npm test                           # library, planner, journal filters, captions and specimen
python scripts/run_library.py      # run every template in Python and R
python3 -m http.server 4173 --directory dist --bind 127.0.0.1
```

`run_library.py` needs numpy, matplotlib, scipy, networkx and biopython, and R with ggplot2, ggrepel, patchwork, igraph, ggraph, pheatmap, jsonlite, png, ape, survival, ragg, hexbin, scales and circlize. It checks each export's 600-dpi metadata against its stated size, treats warnings about removed rows or substituted characters as failures, and refreshes the previews. `scripts/make_library_data.py` regenerates the synthetic example data byte for byte.

On every push to `main`, GitHub Actions run the build, checks and tests and deploy `dist/` to GitHub Pages ([pages.yml](.github/workflows/pages.yml)). A second workflow runs every template in Python and R when the library changes, on `main` and in pull requests ([templates.yml](.github/workflows/templates.yml)).

## Principles

- **Choose by the question and the data.** A format earns its place by revealing a relationship that a sentence cannot.
- **Label the evidence.** Recipes say whether a cited figure verifies the encoding, motivates it, or neither. References say whether metadata, abstract or full text was checked.
- **Make it runnable and checkable.** Templates run in the project's checks, fail loudly on bad input, and export at a stated size.
- **Never invent data.** Previews and example data are synthetic and labelled as such; they show the shape of an input, not a result.

## Contributing and plans

See [CONTRIBUTING](CONTRIBUTING.md) for adding formats, recipes, references and guide changes, and the [roadmap](ROADMAP.md) for what comes next.

## Licensing, credits and citation

Code, including the `plot.py` and `plot.R` templates, is available under the [MIT License](LICENSE); each template carries an SPDX header so the notice travels with copies. Original text, data, guides, example data and previews are available under [CC BY 4.0](LICENSE-CONTENT.md), excluding third-party bibliographic material. Credit **Research Visualization Atlas contributors**, and cite the primary paper behind any scientific claim as well as the atlas; [`CITATION.cff`](CITATION.cff) gives the citation.

Fonts are DM Sans and Instrument Serif under the SIL Open Font License, with licence texts included. Map outlines are [Natural Earth](https://www.naturalearthdata.com/) data (public domain). See the [third-party notices](THIRD_PARTY_NOTICES.md). Method sources for each format are listed in its folder and in the [reading list](docs/journal-atlas.md).
