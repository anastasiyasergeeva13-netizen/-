"""Cross-check tests: every quantity computed two ways must agree to ~0.

This is the course's built-in safety net (кросс-чеки) encoded as tests.
"""
import pytest

from unit_economics import BusinessModel, Channel, analyze, cross_checks, EPS


def _spec():
    model = BusinessModel(avp=5000, n=1.2, cogs_per_sale=3500)
    channels = [
        Channel(name="paid", users=100_000, cpu=13, c1=0.0055),
        Channel(name="organic", users=40_000, cpu=0.5, c1=0.012),
    ]
    return model, channels


def test_all_cross_check_deltas_are_zero():
    model, channels = _spec()
    deltas = cross_checks(model, channels)
    assert deltas, "expected some cross-checks"
    for name, d in deltas.items():
        assert abs(d) <= EPS, f"cross-check {name} drifted by {d}"


def test_report_marks_cross_checks_pass():
    model, channels = _spec()
    report = analyze(model, channels)
    assert report.cross_checks_pass is True
    assert all(abs(d) <= EPS for d in report.cross_check_deltas.values())


def test_cac_cross_check_independent_of_users():
    # CAC = cpu/c1 must equal marketing_spend/customers regardless of user count.
    model = BusinessModel(avp=200, n=1, margin=0.3)
    a = Channel(name="a", users=10, cpu=20, c1=0.01)
    b = Channel(name="b", users=10_000_000, cpu=20, c1=0.01)
    da = cross_checks(model, [a])["cac::a"]
    db = cross_checks(model, [b])["cac::b"]
    assert abs(da) <= EPS and abs(db) <= EPS


def test_cross_checks_hold_at_large_magnitudes():
    # Argus QA finding: with billions of users the absolute-EPS check tripped on
    # float re-association. Relative residuals must stay ~0 at any scale.
    model = BusinessModel(avp=927061.08, n=49.4, margin=0.8836, cogs_first=71720.23)
    ch = Channel(name="x", users=839_642_325.42, cpu=226.79, c1=0.8703)
    report = analyze(model, [ch])
    assert report.cross_checks_pass is True
    assert all(abs(d) <= EPS for d in report.cross_check_deltas.values())


def test_profit_total_cross_check_with_many_channels():
    model = BusinessModel(avp=3000, n=2, cogs_per_sale=0, cogs_first=1000)
    channels = [Channel(name=f"c{i}", users=1000 * i, cpu=i, c1=0.01 * i)
                for i in range(1, 6)]
    deltas = cross_checks(model, channels)
    assert abs(deltas["profit::total"]) <= EPS
