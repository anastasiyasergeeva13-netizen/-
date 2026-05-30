"""Core formula tests: AMPPU, AMPU, profit, CAC, break-even."""
import math

import pytest

from unit_economics import (
    BusinessModel,
    Channel,
    amppu,
    amppu_at,
    ampu,
    profit,
    cac,
    break_even_purchase,
)


def test_amppu_margin_model():
    # Yandex.Music style: avp=200, margin=30%, n=1 -> 60
    m = BusinessModel(avp=200, n=1, margin=0.30)
    assert amppu(m) == pytest.approx(60.0)


def test_amppu_cogs_model():
    # e-commerce: avp=5000, cogs_per_sale=3500, n=1.2 -> (1500)*1.2 = 1800
    m = BusinessModel(avp=5000, n=1.2, cogs_per_sale=3500)
    assert amppu(m) == pytest.approx(1800.0)


def test_amppu_no_costs_defaults_to_avp_times_n():
    m = BusinessModel(avp=100, n=3)
    assert amppu(m) == pytest.approx(300.0)


def test_ampu_and_profit():
    # AMPU = c1*AMPPU - cpu ; profit = users * AMPU
    m = BusinessModel(avp=200, n=1, margin=0.30)  # AMPPU = 60
    ch = Channel(name="paid", users=100_000, cpu=20, c1=0.01)
    assert ampu(m, ch) == pytest.approx(0.01 * 60 - 20)        # -19.4
    assert profit(m, ch) == pytest.approx(100_000 * -19.4)


def test_cac_is_cpu_over_c1():
    ch = Channel(name="paid", users=1000, cpu=20, c1=0.01)
    assert cac(ch) == pytest.approx(2000.0)


def test_cac_infinite_when_no_conversion():
    ch = Channel(name="dead", users=1000, cpu=20, c1=0.0)
    assert cac(ch) == math.inf


def test_amppu_at_cumulative():
    m = BusinessModel(avp=3000, n=3, cogs_first=6000)  # router case
    assert amppu_at(m, 1) == pytest.approx(-3000.0)
    assert amppu_at(m, 2) == pytest.approx(0.0)
    assert amppu_at(m, 3) == pytest.approx(3000.0)


def test_break_even_purchase_router_case():
    m = BusinessModel(avp=3000, n=3, cogs_first=6000)
    assert break_even_purchase(m) == 2  # ceil(6000/3000)


def test_break_even_infinite_when_contribution_nonpositive():
    # per-sale contribution 0 but a one-time cost -> never recouped
    m = BusinessModel(avp=1000, n=5, cogs_per_sale=1000, cogs_first=500)
    assert break_even_purchase(m) == math.inf


def test_break_even_zero_when_no_first_cost():
    m = BusinessModel(avp=100, n=2, margin=0.5)
    assert break_even_purchase(m) == 0.0


def test_break_even_infinite_when_index_exceeds_lifetime():
    # n=0: client never reaches the break-even purchase -> inf (Argus QA finding).
    m = BusinessModel(avp=100, n=0, margin=0.3, cogs_first=50)
    assert break_even_purchase(m) == math.inf
    # k would be 2 but lifetime n=1 < 2 -> still unreachable.
    m2 = BusinessModel(avp=100, n=1, margin=0.3, cogs_first=50)
    assert break_even_purchase(m2) == math.inf
