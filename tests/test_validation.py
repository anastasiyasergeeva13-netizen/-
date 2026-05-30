"""Input validation and edge cases (Argus QA gate)."""
import pytest

from unit_economics import BusinessModel, Channel, analyze, ampu


def test_margin_and_cogs_are_mutually_exclusive():
    with pytest.raises(ValueError):
        BusinessModel(avp=100, n=1, margin=0.3, cogs_per_sale=10)


def test_margin_must_be_fraction():
    with pytest.raises(ValueError):
        BusinessModel(avp=100, n=1, margin=30)  # 30, not 0.30


def test_negative_inputs_rejected():
    with pytest.raises(ValueError):
        BusinessModel(avp=-1, n=1)
    with pytest.raises(ValueError):
        BusinessModel(avp=1, n=-1)
    with pytest.raises(ValueError):
        Channel(name="x", users=-1, cpu=1, c1=0.1)
    with pytest.raises(ValueError):
        Channel(name="x", users=1, cpu=-1, c1=0.1)


def test_conversion_out_of_range_rejected():
    with pytest.raises(ValueError):
        Channel(name="x", users=1, cpu=1, c1=1.5)


def test_analyze_requires_at_least_one_channel():
    with pytest.raises(ValueError):
        analyze(BusinessModel(avp=100, n=1, margin=0.3), [])


def test_zero_conversion_channel_does_not_converge_but_does_not_crash():
    model = BusinessModel(avp=100, n=1, margin=0.3)
    ch = Channel(name="dead", users=1000, cpu=5, c1=0.0)
    r = analyze(model, [ch])
    assert ampu(model, ch) == pytest.approx(-5.0)  # 0*AMPPU - cpu
    assert r.per_channel["dead"]["marketing_converges"] is False
    # CAC is infinite for a non-converting channel; cross-check skips it safely.
    assert r.cross_checks_pass is True


def test_zero_users_channel_blended_handles_division():
    model = BusinessModel(avp=100, n=1, margin=0.3)
    ch = Channel(name="empty", users=0, cpu=5, c1=0.1)
    r = analyze(model, [ch])
    assert r.blended_ampu == 0.0  # no division by zero
