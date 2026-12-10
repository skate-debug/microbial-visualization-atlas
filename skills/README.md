# Research skills

Three skills that take a paper from its research question to its figures to its claims. Each folder works two ways: as a guide for people, published on the [atlas](https://skate-debug.github.io/microbial-visualization-atlas/) from this same text, and as a skill for AI assistants that read `SKILL.md` files.

| Skill | Use it to | Guide |
| --- | --- | --- |
| [academic-assessment](academic-assessment/SKILL.md) | Choose the question a data set can carry, rate candidates on explicit criteria, stress-test the central claim, audit the literature and priority, and give a venue verdict kept apart from the robustness judgement | [Assess](https://skate-debug.github.io/microbial-visualization-atlas/assess/) |
| [research-visualization](research-visualization/SKILL.md) | Design, revise or audit publication figures: one question per panel, encodings chosen by the data, no repeated panels, complete source data and exact exports | [Visualize](https://skate-debug.github.io/microbial-visualization-atlas/visualize/) |
| [scientific-writing](scientific-writing/SKILL.md) | Draft or revise manuscripts in which every claim traces to the project record or a verified source, with reproducible Methods and Results that match the figures | [Write](https://skate-debug.github.io/microbial-visualization-atlas/write/) |

## Install

```bash
cp -R skills/academic-assessment skills/research-visualization skills/scientific-writing ~/.claude/skills/
```

That makes them available to Claude Code in every project; put them in a project's `.claude/skills/` folder to limit them to that project. Other assistants that read `SKILL.md` files take the same folders. Keep each folder whole: `SKILL.md` links to its `references/`, which the assistant reads when a task needs them. The `agents/openai.yaml` files carry display names and default prompts for assistants that use that format.

## How they connect

- The assessment skill hands drafting to **scientific-writing** and figures to **research-visualization** when an assessment leads to text or figures.
- The visualization skill reads [`references/format-index.md`](research-visualization/references/format-index.md), generated from the atlas's format library. It lists every format by data structure with when to use and avoid it, its main pitfall and its Python and R templates, and the skill starts from those templates.
- All three share the same evidence rules: nothing is invented, every check is recorded, and procedure never stands in for evidence.

## House rules and your own

Each skill states house rules, such as APA 7 when no citation style is given, restrained dashes and quotation marks, short headings and 600-dpi exports at a stated size. The author's explicit instructions and the target journal's requirements take precedence. Record constraints that apply to one project only in a project note; the writing skill includes a [template](scientific-writing/references/project-context-template.md) for one.

## Provenance

These skills began as one researcher's personal skills, which remain unchanged in [skate-debug/research-skills](https://github.com/skate-debug/research-skills). They were adapted here for use in any STEM field:

- names lost their `personal-` prefix, and cross-references use the new names;
- "the user" became "the author", and personal requirements became house rules that the author's or journal's instructions override;
- the citation rule now defaults to APA 7 instead of requiring it;
- examples tied to one manuscript were generalised, and the project-specific context file was replaced by a generic project-context template;
- the assessment skill notes how its tests and literature sources carry over to other fields;
- the visualization skill gained the format index and the library's default palette.

Procedures, checks and decision criteria are otherwise unchanged.

## Licence

The skill text is available under [CC BY 4.0](../LICENSE-CONTENT.md): you may share and adapt it, crediting Research Visualization Atlas contributors. Each zip on the site includes a `NOTICE.md` with these terms.
