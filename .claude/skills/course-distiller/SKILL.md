---
name: course-distiller
description: >-
  Distill transcriptions of Ilya Krasinsky's productHeroes course (and similar
  product/unit-economics lectures) into a structured knowledge base of theses,
  skills, techniques, tools and frameworks. Use when the user provides a course
  transcript / .docx / .m4a transcription and wants to extract standards,
  build a skills base, or feed material to sub-agents. Triggers: "транскрибация",
  "productHeroes", "Красинский", "выпиши тезисы/навыки/фреймворки", "база
  стандартов".
---

# Course Distiller — productHeroes / Krasinsky transcript → knowledge base

Turns a raw lecture transcription into a fact-grounded knowledge base that other
skills and sub-agents consume. Built for unit-economics / product lectures where
the signal is buried in conversational noise (chat reactions, "плюсики",
technical glitches).

## When to use
- A transcript (.docx/.txt/.m4a→text) of a productHeroes / Krasinsky lesson.
- The user asks to extract theses, skills, techniques, tools, frameworks, or to
  build a "база стандартов / скилов / субагентов".

## Procedure

1. **Extract text.** For `.docx`: it is a zip — read `word/document.xml`, strip
   tags, unescape entities (see `scripts/extract_docx.py` in repo root). For
   `.m4a` already transcribed, read the produced text.

2. **Strip noise, keep facts.** Drop: greetings, "плюсики", "кайфуем", figma
   freezes, RKN/VPN glitches, name call-outs. Keep: definitions, formulas,
   numbers, named frameworks, cause→effect claims, anti-patterns. Always keep a
   timecode/anchor so every extracted item is traceable to a fact.

3. **Classify each kept fact** into exactly one bucket:
   - **Thesis (T)** — a claim about how the world works.
   - **Skill/technique (S)** — something the practitioner *does*.
   - **Framework (F)** — a reusable model with parts/formulas.
   - **Tool** — a named instrument.
   - **Metric/term** — goes to the glossary with synonyms (the industry uses
     100–500 names for the same thing — record synonyms explicitly).
   - **Cognitive bias / anti-pattern**.

4. **Write to the knowledge base** (create if missing):
   - `knowledge-base/00-master-theses.md` — T/S/F/tools tables.
   - `knowledge-base/glossary/glossary.md` — metrics + synonyms.
   - `knowledge-base/frameworks/<name>.md` — one file per framework, with the
     actual formulas and worked numeric examples from the transcript.
   - `knowledge-base/standards/<NN>-<slug>.md` — see standards format below.

5. **Apply the course's own rules while distilling** (dogfooding):
   - Falsify, don't confirm: for each thesis note what fact would refute it.
   - Cross-check numbers: re-derive any formula two ways; flag if it disagrees.
   - Prefer cohorts over averages when the transcript gives segmented data.
   - Mark anything stated as "так сложилось" as a cargo-cult growth point.

6. **Hand off.** Emit a short manifest of what was created so the orchestrator
   can route follow-up work (causal graph, falsification, engine).

## Standard file format (`knowledge-base/standards/NN-slug.md`)
```
# Standard NN — <title>
- **Scope:** when this applies
- **Rule:** the imperative, testable rule
- **Rationale (from course):** quote/anchor
- **Cross-check:** how to verify you followed it
- **Anti-pattern:** what people do instead (the cargo-cult version)
```

## Output contract
- Every item is traceable to a transcript fact (no invented numbers).
- Synonyms are recorded, not collapsed silently.
- Formulas appear with at least one worked numeric example.
- A `MANIFEST` block lists created/updated files.

See the populated base in `knowledge-base/` for a complete worked example built
from `[PHs26] Испытание 0`.
