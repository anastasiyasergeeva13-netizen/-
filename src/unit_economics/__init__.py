"""Universal unit-economics engine (productHeroes / Krasinsky method).

Client-agnostic: one engine, parameterised per business model and channel.
Implements AMPPU, AMPU, profit, CAC (as a *derived* metric), the three
convergence criteria (client / marketing / finance), cash-gap detection and
built-in cross-checks (compute a value two ways → must agree to ~0).
"""
from .models import BusinessModel, Channel
from .engine import (
    amppu,
    amppu_at,
    ampu,
    profit,
    cac,
    break_even_purchase,
    analyze,
    cross_checks,
    ConvergenceReport,
    EPS,
)

__all__ = [
    "BusinessModel",
    "Channel",
    "amppu",
    "amppu_at",
    "ampu",
    "profit",
    "cac",
    "break_even_purchase",
    "analyze",
    "cross_checks",
    "ConvergenceReport",
    "EPS",
]
