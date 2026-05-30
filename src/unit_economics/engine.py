"""Core unit-economics engine.

Pure functions over :class:`BusinessModel` and :class:`Channel`. No client- or
domain-specific branching: behaviour is fully determined by the inputs.

Key formulas (see knowledge-base/frameworks/unit-economics-skeleton.md):
    AMPPU = cm_per_sale * n - cogs_first
    AMPU  = c1 * AMPPU - cpu
    Profit = users * AMPU
    CAC    = cpu / c1                      # DERIVED, not a base metric
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .models import BusinessModel, Channel

# Relative tolerance for cross-checks. Cross-check residuals are normalised by
# the magnitude of the operands (see _residual), so a single fixed tolerance is
# valid at any scale — large revenues no longer trip the safety net via float
# re-association noise.
EPS = 1e-9


def _residual(a: float, b: float) -> float:
    """Scale-invariant difference between two values that should be equal.

    Returns ``(a - b) / max(1, |a|, |b|)`` so the tolerance EPS works whether the
    quantities are kopecks or billions.
    """
    scale = max(1.0, abs(a), abs(b))
    return (a - b) / scale


def _z(x: float) -> float:
    """Normalise signed zero (-0.0) to 0.0 for clean display."""
    return x + 0.0


def amppu(model: BusinessModel) -> float:
    """AMPPU — Average Margin Per Paying User over the full lifetime."""
    return model.contribution_margin_per_sale() * model.n - model.cogs_first


def amppu_at(model: BusinessModel, k: float) -> float:
    """Cumulative margin per paying user after ``k`` purchases.

    Lets us locate the cash gap on the paying client and the break-even month.
    """
    if k < 0:
        raise ValueError("k must be non-negative")
    return model.contribution_margin_per_sale() * k - model.cogs_first


def break_even_purchase(model: BusinessModel) -> float:
    """Purchase index at which the paying client turns non-negative.

    Returns ``math.inf`` when break-even is unreachable: either the per-sale
    contribution is non-positive (the one-time first-sale cost can never be
    recouped — a structural dead-effort zone), OR the break-even index exceeds
    the client's lifetime purchases ``n`` (they churn before paying it back).
    """
    cm = model.contribution_margin_per_sale()
    if model.cogs_first <= 0:
        return 0.0 if cm >= 0 else math.inf
    if cm <= 0:
        return math.inf
    k = float(math.ceil(model.cogs_first / cm))
    return k if k <= model.n else math.inf


def ampu(model: BusinessModel, channel: Channel) -> float:
    """AMPU — Average Margin Per (attracted) User for a given channel."""
    return channel.c1 * amppu(model) - channel.cpu


def profit(model: BusinessModel, channel: Channel) -> float:
    """Total margin contributed by a channel = users * AMPU."""
    return channel.users * ampu(model, channel)


def cac(channel: Channel) -> float:
    """Customer Acquisition Cost = CPU / C1 (DERIVED metric).

    Returns ``math.inf`` if the channel converts nobody — surfacing that CAC
    hides the real base metrics (c1, cpu) rather than being one itself.
    """
    if channel.c1 <= 0:
        return math.inf
    return channel.cpu / channel.c1


@dataclass
class ConvergenceReport:
    """Result of :func:`analyze`. Booleans are convergence criteria."""

    amppu: float
    break_even_purchase: float
    client_converges: bool          # AMPPU > 0 over lifetime
    client_cash_gap: bool           # first-sale margin < 0 (COGS_first > first margin)
    per_channel: dict = field(default_factory=dict)   # name -> {ampu, profit, cac, marketing_converges}
    blended_ampu: float = 0.0
    blended_defined: bool = True    # False when there are no attracted users
    blended_marketing_converges: bool = False
    finance_profit: float = 0.0
    finance_converges: bool = False
    total_users: float = 0.0
    cross_check_deltas: dict = field(default_factory=dict)
    cross_check_skipped: list = field(default_factory=list)
    cross_checks_pass: bool = True

    @property
    def converges(self) -> bool:
        """Overall: all three criteria (client, blended marketing, finance)."""
        return (
            self.client_converges
            and self.blended_marketing_converges
            and self.finance_converges
        )

    def summary(self, currency: str = "₽") -> str:
        cur = f" {currency}".rstrip()

        def money(x: float) -> str:
            return f"{_z(x):,.2f}{cur}"

        be = ("never (churns first)" if self.break_even_purchase == math.inf
              else f"#{self.break_even_purchase:g}")
        lines = [
            "== UNIT ECONOMICS REPORT ==" + (f"  (currency: {currency})" if currency else ""),
            f"AMPPU (lifetime, per paying user): {money(self.amppu)}",
            f"Break-even at purchase: {be}",
            "",
            "Channels:",
        ]
        for name, m in self.per_channel.items():
            verdict = "OK" if m["marketing_converges"] else "CASH GAP"
            cac_v = "inf" if m["cac"] == math.inf else money(m["cac"])
            lines.append(
                f"  {name:<10} | AMPU {money(m['ampu'])} | "
                f"profit {money(m['profit'])} | CAC {cac_v} | marketing: {verdict}"
            )
        blended = "N/A (no users)" if not self.blended_defined else money(self.blended_ampu)
        gap = "YES" if self.client_cash_gap else "NO"
        lines += [
            "",
            "Convergence criteria (3):",
            f"  [{'PASS' if self.client_converges else 'FAIL'}] client    — "
            f"AMPPU > 0  (cash gap on paying client: {gap})",
            f"  [{'PASS' if self.blended_marketing_converges else 'FAIL'}] marketing — "
            f"blended AMPU > 0  (blended AMPU: {blended})",
            f"  [{'PASS' if self.finance_converges else 'FAIL'}] finance   — "
            f"profit - fixed costs > 0  (finance profit: {money(self.finance_profit)})",
            f"Cross-checks: {'PASS' if self.cross_checks_pass else 'FAIL'}"
            + (f"  (skipped: {', '.join(self.cross_check_skipped)})"
               if self.cross_check_skipped else ""),
            "",
            f">>> OVERALL: {'CONVERGED' if self.converges else 'NOT CONVERGED'} <<<",
        ]
        return "\n".join(lines)


def cross_checks(model: BusinessModel, channels: list[Channel]) -> dict[str, float]:
    """Compute key quantities two independent ways; residuals must be ~0.

    Residuals are scale-invariant (see :func:`_residual`), so a non-zero residual
    means a real error (formula or data), not float rounding at large magnitudes.
    """
    deltas: dict[str, float] = {}
    a = amppu(model)

    # Cross-check 1: total profit two ways, per channel and aggregated.
    total_direct = 0.0
    total_expanded = 0.0
    for ch in channels:
        direct = ch.users * (ch.c1 * a - ch.cpu)
        expanded = (ch.users * ch.c1) * a - ch.users * ch.cpu
        deltas[f"profit::{ch.name}"] = _residual(direct, expanded)
        total_direct += direct
        total_expanded += expanded
    deltas["profit::total"] = _residual(total_direct, total_expanded)

    # Cross-check 2: CAC two ways = CPU/C1 vs marketing_spend/customers.
    # Needs actual customers (users * c1 > 0); else it is 0/0 — skip honestly.
    for ch in channels:
        if ch.customers <= 0:
            continue
        deltas[f"cac::{ch.name}"] = _residual(ch.cpu / ch.c1,
                                              ch.marketing_spend / ch.customers)

    # Cross-check 3: AMPPU recomposed from cumulative purchases.
    deltas["amppu::recompose"] = _residual(a, amppu_at(model, model.n))

    return deltas


def analyze(
    model: BusinessModel,
    channels: list[Channel],
    fixed_costs: float = 0.0,
) -> ConvergenceReport:
    """Full convergence analysis across all channels/cohorts.

    Args:
        model: product-side economics (shared).
        channels: acquisition channels / cohorts, each with own cpu & c1.
        fixed_costs: period fixed costs for the finance-level criterion
            (salaries, rent of router warehouse, etc.).

    Returns:
        ConvergenceReport with per-channel and blended results, the three
        convergence criteria, cash-gap flags and cross-check residuals.
    """
    if not channels:
        raise ValueError("at least one channel is required")

    a = amppu(model)
    cm_first = amppu_at(model, 1)  # margin after the first (costly) sale

    per_channel: dict[str, dict] = {}
    skipped: list[str] = []
    total_profit = 0.0
    total_users = 0.0
    for ch in channels:
        ch_ampu = ampu(model, ch)
        per_channel[ch.name] = {
            "ampu": ch_ampu,
            "profit": ch.users * ch_ampu,
            "cac": cac(ch),
            "marketing_converges": ch_ampu > EPS,
        }
        if ch.customers <= 0:
            skipped.append(f"cac::{ch.name}")
        total_profit += ch.users * ch_ampu
        total_users += ch.users

    blended_defined = total_users > 0
    blended_ampu = total_profit / total_users if blended_defined else 0.0
    finance_profit = total_profit - fixed_costs

    deltas = cross_checks(model, channels)
    checks_pass = all(abs(d) <= EPS for d in deltas.values())

    return ConvergenceReport(
        amppu=a,
        break_even_purchase=break_even_purchase(model),
        client_converges=a > EPS,
        client_cash_gap=cm_first < -EPS,
        per_channel=per_channel,
        blended_ampu=blended_ampu,
        blended_defined=blended_defined,
        blended_marketing_converges=blended_defined and blended_ampu > EPS,
        finance_profit=finance_profit,
        finance_converges=finance_profit > EPS,
        total_users=total_users,
        cross_check_deltas=deltas,
        cross_check_skipped=skipped,
        cross_checks_pass=checks_pass,
    )
