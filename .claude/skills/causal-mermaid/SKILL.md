---
name: causal-mermaid
description: >-
  Build cause-and-effect (причинно-следственный граф) Mermaid diagrams from
  analysis, and render them to SVG/PNG. Use when the user wants a causal graph,
  cause→effect chain, fishbone/Ishikawa root-cause analysis, dependency graph,
  or "граф причинно-следственных связей". Encodes a canonical flowchart pattern
  with edge polarity (+/-), root-cause and dead-effort-zone highlighting, and a
  dual renderer (local mmdc with Kroki HTTP fallback). Triggers: "mermaid",
  "причинно-следственный граф", "causal graph", "fishbone", "root cause".
---

# Causal Mermaid — cause→effect graphs as Mermaid + render

Produces a **`flowchart`** (not `ishikawa-beta`) because only flowcharts give
edge labels (causal polarity), `subgraph` grouping (cause categories) and
`classDef` highlighting (root causes / dead-effort zones). Synthesised from
real OSS skills: Agents365-ai/mermaid-skill, awesome-skills/mermaid-syntax-skill,
mgranberry/mermaid-diagram-skill, zcstarr/casually-looped (polarity convention).

## When to use
- Turn a set of cause→effect claims (e.g. distilled course theses) into a graph.
- Root-cause analysis; show where effort is wasted ("dead-effort zone").

## Canonical pattern
- Layout: **root causes on the left**, flowing right to the **outcome**.
- **Node shapes carry meaning:** `["..."]` = cause/factor; `(["..."])` = effect/
  outcome; `{"..."}` = decision/condition; `((""))` = terminal root cause.
- **Edge labels encode the relation:** `-->|"+"|` reinforcing, `-->|"-"|`
  mitigating, append `//` (`|"- //"|`) for a **delayed** effect.
- **`subgraph` per cause category** (Ishikawa 6M, or domain categories).
- **`classDef` highlights:** `rootCause` solid red, `deadEffort` amber + dashed
  stroke (wasted effort), `effect` blue. Define all `classDef` at the bottom.

```mermaid
flowchart LR
    rc1["Unclear / blurred context"]:::rootCause
    subgraph Process["Process"]
        p1["Re-work loops"]
        p2["Manual QA passes"]:::deadEffort
    end
    out(["Missed outcome"]):::effect
    rc1 -->|"+ drives"| p1
    rc1 -->|"+ allows"| p2
    p1 -->|"+"| out
    p2 -->|"- //"| out
    classDef rootCause  fill:#7f1d1d,stroke:#ef4444,color:#fff,stroke-width:2px;
    classDef deadEffort fill:#78350f,stroke:#f59e0b,color:#fff,stroke-dasharray:5 5;
    classDef effect     fill:#1e3a8a,stroke:#60a5fa,color:#fff,stroke-width:2px;
```

## Syntax guardrails (prevent ~90% of failures)
- **Quote every label** with special chars: `A["Text (with) parens, commas"]`.
- **Never** use the bare reserved word `end` as a node id/label.
- Avoid node ids containing `o`/`x` directly adjacent to an edge (`a---ox`).
- Comments are `%%`. Escape commas inside `stroke-dasharray` as `5\,5` if needed.
- One statement per line; keep ids short, labels human in quotes.

## Rendering (dual strategy — see `scripts/render_mermaid.sh`)
1. **Probe for local `mmdc`** (`@mermaid-js/mermaid-cli`). If present:
   `mmdc -i graph.mmd -o graph.svg -t dark -b transparent` (and `.png`).
2. **Fallback to Kroki HTTP** (curl-only, zero install) when `mmdc` is absent.
3. After rendering, **visually inspect** the output and self-correct overlaps /
   syntax errors, then re-render.

## Output contract
- A `.mmd` source file in `diagrams/`.
- Rendered `.svg` (and `.png` if possible).
- Every edge has a polarity label; root causes and dead-effort nodes are styled.
- A short legend mapping colours/shapes to meaning.
