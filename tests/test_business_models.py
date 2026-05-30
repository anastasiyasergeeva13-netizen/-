"""Universality + the three worked cases from the course.

One engine, multiple business models — proving the code is client-agnostic.
"""
import pytest

from unit_economics import BusinessModel, Channel, analyze


def test_case1_subscription_yandex_music_does_not_converge_on_paid():
    # AMPPU(1mo) = 200*0.3*1 = 60; paid CPU=20, C1=1% -> AMPU = -19.4 < 0.
    model = BusinessModel(avp=200, n=1, margin=0.30)
    paid = Channel(name="paid", users=100_000, cpu=20, c1=0.01)
    r = analyze(model, [paid])
    assert r.amppu == pytest.approx(60.0)
    assert r.per_channel["paid"]["marketing_converges"] is False
    assert r.converges is False


def test_case2_ecommerce_china_blended_converges_but_paid_does_not():
    # Factor analysis: blended (avg) hides that the PAID channel is underwater
    # while organic carries the business — the course's core lesson.
    model = BusinessModel(avp=5000, n=1.2, cogs_per_sale=3500)  # AMPPU=1800
    paid = Channel(name="paid", users=100_000, cpu=13, c1=0.0055)      # AMPU ~ 9.9-13<0
    organic = Channel(name="organic", users=60_000, cpu=0.5, c1=0.02)  # strongly +
    r = analyze(model, [paid, organic])
    assert r.per_channel["paid"]["marketing_converges"] is False
    assert r.per_channel["organic"]["marketing_converges"] is True
    # Blended can still be positive — proving "average lies".
    assert r.blended_marketing_converges is True


def test_case3_router_cash_gap_on_paying_client():
    # First payment 3000, first-sale costs 6000 -> negative on month 1.
    model = BusinessModel(avp=3000, n=3, cogs_per_sale=0, cogs_first=6000)
    ch = Channel(name="direct", users=900, cpu=10, c1=20 / 900)
    r = analyze(model, [ch])
    assert r.client_cash_gap is True          # cash gap on paying client
    assert r.break_even_purchase == 2         # converges by the 3rd purchase
    assert r.amppu == pytest.approx(3000.0)  # full lifetime (n=3) is positive
    assert r.client_converges is True         # over lifetime, AMPPU > 0


def test_finance_criterion_uses_fixed_costs():
    model = BusinessModel(avp=200, n=12, margin=0.30)  # AMPPU = 720
    ch = Channel(name="organic", users=10_000, cpu=1, c1=0.10)  # AMPU=71
    no_fixed = analyze(model, [ch], fixed_costs=0)
    heavy_fixed = analyze(model, [ch], fixed_costs=10_000_000)
    assert no_fixed.finance_converges is True
    assert heavy_fixed.finance_converges is False
    # client & marketing can converge while FINANCE does not.
    assert heavy_fixed.client_converges is True
    assert heavy_fixed.blended_marketing_converges is True
    assert heavy_fixed.converges is False


def test_overall_converges_requires_all_three_criteria():
    model = BusinessModel(avp=1000, n=2, margin=0.5)  # AMPPU=1000
    ch = Channel(name="organic", users=5000, cpu=10, c1=0.2)  # AMPU=190
    r = analyze(model, [ch], fixed_costs=100_000)
    assert r.client_converges and r.blended_marketing_converges
    assert r.finance_converges and r.converges
