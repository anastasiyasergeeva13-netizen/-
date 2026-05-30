"""CLI and report-rendering tests."""
import json

import pytest

from unit_economics import BusinessModel, Channel, analyze, amppu_at
from unit_economics.cli import run, main


SPEC = {
    "model": {"avp": 200, "n": 1, "margin": 0.30},
    "channels": [
        {"name": "paid", "users": 100000, "cpu": 20, "c1": 0.01},
        {"name": "organic", "users": 50000, "cpu": 0, "c1": 0.03},
    ],
    "fixed_costs": 0,
}


def test_cli_run_produces_summary():
    out = run(SPEC)
    assert "AMPPU (lifetime, per paying user): 60.00" in out
    assert "paid" in out and "AMPU" in out
    assert "OVERALL:" in out
    assert "₽" in out  # default currency label


def test_cli_main_reads_file(tmp_path, capsys):
    p = tmp_path / "spec.json"
    p.write_text(json.dumps(SPEC), encoding="utf-8")
    code = main([str(p)])
    captured = capsys.readouterr()
    assert code == 0
    assert "AMPPU (lifetime" in captured.out


def test_cli_main_reports_bad_spec(tmp_path, capsys):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps({"model": {"avp": 1, "n": 1, "margin": 30},
                             "channels": []}), encoding="utf-8")
    code = main([str(p)])
    captured = capsys.readouterr()
    assert code == 2
    assert "error:" in captured.err


def test_cli_help():
    assert main(["--help"]) == 0


def test_report_summary_mentions_all_three_criteria():
    model = BusinessModel(avp=200, n=1, margin=0.30)
    ch = Channel(name="paid", users=100_000, cpu=20, c1=0.01)
    summary = analyze(model, [ch]).summary()
    for token in ("Convergence criteria (3)", "client", "marketing", "finance",
                  "Cross-checks:", "OVERALL"):
        assert token in summary


def test_summary_currency_is_configurable():
    model = BusinessModel(avp=200, n=1, margin=0.30)
    ch = Channel(name="paid", users=100_000, cpu=20, c1=0.01)
    assert "$" in analyze(model, [ch]).summary(currency="$")


def test_amppu_at_rejects_negative_k():
    with pytest.raises(ValueError):
        amppu_at(BusinessModel(avp=100, n=1, margin=0.3), -1)
