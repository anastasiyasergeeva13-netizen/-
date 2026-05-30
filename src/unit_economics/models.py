"""Input models for the universal unit-economics engine.

Everything is parametric so the SAME engine serves any client / business model:
subscription, e-commerce, marketplace, B2B (long deal cycle), freemium,
transactional, edtech with post-sale costs. The differences between business
models live entirely in how AMPPU is parameterised (see the course: "бизнес-
модели отличаются формулой AMPPU").
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BusinessModel:
    """Product-side economics — shared across acquisition channels.

    AMPPU = contribution_margin_per_sale * n - cogs_first

    where ``contribution_margin_per_sale`` is derived as:
      * ``avp * margin``          if a gross ``margin`` fraction is given
                                  (subscription / services), else
      * ``avp - cogs_per_sale``   if an absolute per-sale COGS is given
                                  (e-commerce), else
      * ``avp``                   (no per-sale costs).

    Args:
        avp: Average payment — what the *user pays* per purchase (средний чек).
            For GMV/marketplace models pass the take (margin-bearing) amount,
            not the gross GMV.
        n: Average number of payments over the client's lifetime (>= 0). This is
            the *honest* cohort-based count (e.g. ~1.2), NOT pseudo 1/churn.
        margin: Gross margin fraction in [0, 1] for margin-based models.
        cogs_per_sale: Absolute cost of goods sold per sale (e-commerce). Mutually
            exclusive with ``margin``.
        cogs_first: One-time cost incurred on the FIRST sale only (sales premium,
            hardware such as a router, onboarding). Drives the cash gap on the
            paying client.
    """

    avp: float
    n: float
    margin: float | None = None
    cogs_per_sale: float | None = None
    cogs_first: float = 0.0

    def __post_init__(self) -> None:
        if self.avp < 0:
            raise ValueError("avp (average payment) must be non-negative")
        if self.n < 0:
            raise ValueError("n (lifetime purchases) must be non-negative")
        if self.margin is not None and self.cogs_per_sale is not None:
            raise ValueError("specify either margin OR cogs_per_sale, not both")
        if self.margin is not None and not (0.0 <= self.margin <= 1.0):
            raise ValueError("margin must be a fraction in [0, 1]")
        if self.cogs_first < 0:
            raise ValueError("cogs_first must be non-negative")

    def contribution_margin_per_sale(self) -> float:
        """Margin contributed by one recurring sale (before one-time costs)."""
        if self.margin is not None:
            return self.avp * self.margin
        if self.cogs_per_sale is not None:
            return self.avp - self.cogs_per_sale
        return self.avp


@dataclass(frozen=True)
class Channel:
    """An acquisition channel / cohort with its OWN cost and conversion.

    The course insists paid and organic (and new vs old cohorts) are "parallel
    realities" — averaging them hides opposite-direction effects. So conversion
    (c1) and cost-per-user (cpu) live on the channel, not the product.

    Args:
        name: Channel/cohort label (e.g. "paid", "organic", "new", "old").
        users: Flow of attracted users/leads in the period (>= 0).
        cpu: Cost per attracted user (стоимость привлечения пользователя). For
            organic this may be ~0 or a small amortised SEO cost.
        c1: Conversion to first payment, a fraction in [0, 1].
    """

    name: str
    users: float
    cpu: float
    c1: float

    def __post_init__(self) -> None:
        if self.users < 0:
            raise ValueError("users must be non-negative")
        if self.cpu < 0:
            raise ValueError("cpu must be non-negative")
        if not (0.0 <= self.c1 <= 1.0):
            raise ValueError("c1 (conversion) must be a fraction in [0, 1]")

    @property
    def customers(self) -> float:
        """Paying customers produced by this channel = users * c1."""
        return self.users * self.c1

    @property
    def marketing_spend(self) -> float:
        """Total acquisition spend on this channel = users * cpu."""
        return self.users * self.cpu
