---
name: hypothesis-falsifier
description: >-
  Falsify (try to REFUTE, not confirm) a set of hypotheses/expectations against
  facts, and produce a gaps + falsification table. Implements the scientific
  method taught in Krasinsky's course ("фальсификация, опровержение гипотезы";
  Sherlock Holms: eliminate alternatives). Use when the user asks to write down
  expectations and then falsify them, verify "I fixed everything", check claims
  against evidence, or build a gap table. Triggers: "фальсифицируй", "опровергни
  гипотезу", "таблица гепов", "falsify", "проверь что всё исправил".
---

# Hypothesis Falsifier — refute, don't confirm

Encodes the course's core move: **you cannot prove a hypothesis, you can only
fail to refute it; actively hunt the refuting fact.** Guards against confirmation
bias and cherry-picking by requiring a "prediction of failure" for every claim.

## When to use
- The user wrote expectations/priors and wants them falsified against facts.
- Verifying a "done"/"fixed everything" claim (treat it as a hypothesis to break).
- Any "is this actually true?" check where evidence exists or can be produced.

## Procedure
For **each** hypothesis `H`:
1. **Restate `H` as a falsifiable statement.** If no fact could refute it, it is
   not a hypothesis → mark `UNTESTABLE` and reformulate.
2. **Write the failure prediction:** what observation would refute `H`.
3. **Hunt the refuting fact** — prefer the strongest available evidence:
   - read the source document / data,
   - **run code / tests** (execution beats opinion),
   - **cross-check** a number computed two ways (must agree to 0),
   - segment by cohort (averages hide opposite-direction effects).
4. **Verdict:** `FALSIFIED` | `SURVIVED` | `REFINED` | `UNTESTABLE`.
   - `SURVIVED` ≠ "proven" — say "not yet refuted".
5. **Record the GAP:** the delta between expectation and fact, with the evidence
   anchor (file:line, test name, computed numbers).

## Anti-patterns to refuse
- Confirming your own hypothesis; quoting only supporting facts (cherry-picking).
- Trusting a model/agent/formula output at 100% without a cross-check.
- Conflating "found no refutation" with "proved true".

## Output: the gaps + falsification table
```
| ID | Hypothesis | Failure prediction | Evidence (anchor) | Verdict | Gap |
```
Write it to `docs/02-falsification-table.md` (priors) and
`docs/03-verification-report.md` (the "everything is fixed" check, backed by a
real test run / cross-check output pasted in).

## Definition of done for a falsification pass
- Every `H` has a verdict **backed by a concrete, re-runnable artifact**.
- At least one `H` was genuinely stress-tested to the point it *could* have
  failed (otherwise the pass is theatre).
- Gaps are actionable (each points to a fix or an explicit "won't fix + why").
