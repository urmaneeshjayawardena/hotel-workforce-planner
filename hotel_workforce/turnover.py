"""Section 2B: how long staff stay, as a geometric series.

If a member of staff stays each year with probability r, they work the first
year for certain, the second with probability r, the third with r^2, and so
on. Expected years of service is 1 + r + r^2 + ... = 1/(1 - r), which only has
a finite sum when |r| < 1.
"""

import math
from dataclasses import dataclass

from . import cost
from .params import HotelParams

# Yearly retention rates from the problem statement. Kitchens lose staff fastest.
DEPARTMENT_RETENTION = {
    "kitchen": 0.70,
    "front desk": 0.80,
    "housekeeping": 0.90,
}

# The problem asks for our own figure here. This is a round placeholder for
# advertising, interviewing and training one replacement; override it per hotel.
DEFAULT_COST_PER_HIRE_LKR = 100_000


@dataclass(frozen=True)
class DepartmentTenure:
    """One row of the department tenure table."""

    department: str
    retention: float
    tenure: float
    terms_for_99: int


@dataclass(frozen=True)
class TurnoverCost:
    """Replacement hires a year for a team and what they cost, in LKR."""

    staff: float
    retention: float
    hires_per_year: float
    cost_per_hire_lkr: float

    @property
    def annual_cost_lkr(self) -> float:
        return self.hires_per_year * self.cost_per_hire_lkr


def converges(r: float) -> bool:
    """Whether 1 + r + r^2 + ... has a finite sum: only when |r| < 1.

    For r >= 1 every term is at least 1, so the partial sums grow without
    bound; for r <= -1 they swing back and forth and never settle.
    """
    return abs(r) < 1


def expected_tenure(r: float) -> float:
    """Expected years of service, the sum to infinity 1/(1 - r)."""
    _check_retention(r)
    return 1 / (1 - r)


def partial_sum(r: float, n: int) -> float:
    """S_n = 1 + r + ... + r^(n-1) = (1 - r^n)/(1 - r): tenure counted over n years."""
    _check_retention(r)
    _check_terms(n)
    return (1 - r**n) / (1 - r)


def partial_sums(r: float, n: int) -> list[float]:
    """S_1 to S_n added up term by term, to show them climbing toward 1/(1 - r)."""
    _check_retention(r)
    _check_terms(n)
    sums, total, term = [], 0.0, 1.0
    for _ in range(n):
        total += term
        sums.append(total)
        term *= r
    return sums


def terms_for_share(r: float, share: float = 0.99) -> int:
    """Smallest n with S_n at least `share` of the full sum.

    S_n divided by 1/(1 - r) is 1 - r^n, so this is the first n with
    r^n <= 1 - share. Counting up avoids ceil(log(...)) landing one too high
    when r^n hits the limit exactly but rounds a hair above it.
    """
    _check_retention(r)
    if not 0 < share < 1:
        raise ValueError("share must be between 0 and 1")
    remainder = 1 - share
    n, tail = 0, 1.0
    while tail > remainder and not math.isclose(tail, remainder):
        tail *= r
        n += 1
    return n


def department_tenures(
    retention: dict[str, float] = DEPARTMENT_RETENTION,
) -> list[DepartmentTenure]:
    """Expected tenure and terms for 99% for each department, in the order given."""
    return [
        DepartmentTenure(
            department=name,
            retention=r,
            tenure=expected_tenure(r),
            terms_for_99=terms_for_share(r),
        )
        for name, r in retention.items()
    ]


def yearly_hires(staff: float, r: float) -> float:
    """Leavers to replace each year: the (1 - r) share of the team that does not stay."""
    _check_retention(r)
    if staff < 0:
        raise ValueError("staff must not be negative")
    return staff * (1 - r)


def housekeeping_turnover(
    params: HotelParams,
    retention: float = DEPARTMENT_RETENTION["housekeeping"],
    cost_per_hire_lkr: float = DEFAULT_COST_PER_HIRE_LKR,
) -> TurnoverCost:
    """Yearly hires and turnover cost for the x* housekeepers the cost model recommends.

    x* is kept unrounded, as in the problem statement, so the hires are an
    expected count: R = 60 with r = 0.8 gives 14.4 * 0.2 = 2.88, about 3 a year.
    """
    if cost_per_hire_lkr < 0:
        raise ValueError("cost per hire must not be negative")
    staff = cost.optimise(params).x
    return TurnoverCost(
        staff=staff,
        retention=retention,
        hires_per_year=yearly_hires(staff, retention),
        cost_per_hire_lkr=cost_per_hire_lkr,
    )


def _check_terms(n: int) -> None:
    if n < 1:
        raise ValueError("number of terms must be a positive integer")


def _check_retention(r: float) -> None:
    # A retention rate is a probability, and r = 1 would mean nobody ever leaves.
    if not 0 <= r < 1:
        raise ValueError(
            "retention rate must be at least 0 and below 1; "
            "the tenure series diverges for r >= 1"
        )
