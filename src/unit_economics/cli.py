"""Command-line interface for the universal unit-economics engine.

Reads a JSON spec (file path or stdin) and prints the convergence report.

Spec format:
{
  "model":  {"avp": 200, "n": 1, "margin": 0.30, "cogs_first": 0},
  "channels": [
    {"name": "paid",    "users": 100000, "cpu": 20, "c1": 0.01},
    {"name": "organic", "users":  50000, "cpu":  0, "c1": 0.03}
  ],
  "fixed_costs": 0
}

Usage:
    python -m unit_economics.cli spec.json
    cat spec.json | python -m unit_economics.cli -
"""
from __future__ import annotations

import json
import sys

from .models import BusinessModel, Channel
from .engine import analyze


def _load(raw: str) -> dict:
    return json.loads(raw)


def run(spec: dict) -> str:
    model = BusinessModel(**spec["model"])
    channels = [Channel(**c) for c in spec["channels"]]
    report = analyze(model, channels, fixed_costs=spec.get("fixed_costs", 0.0))
    return report.summary(currency=spec.get("currency", "₽"))


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    src = argv[0]
    if src == "-":
        raw = sys.stdin.read()
    else:
        with open(src, encoding="utf-8") as fh:
            raw = fh.read()
    try:
        print(run(_load(raw)))
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
