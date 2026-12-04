"""Section 2B: how long staff stay, as a geometric series.

If a member of staff stays each year with probability r, they work the first
year for certain, the second with probability r, the third with r^2, and so
on. Expected years of service is 1 + r + r^2 + ... = 1/(1 - r), which only has
a finite sum when |r| < 1.
"""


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


def _check_retention(r: float) -> None:
    # A retention rate is a probability, and r = 1 would mean nobody ever leaves.
    if not 0 <= r < 1:
        raise ValueError(
            "retention rate must be at least 0 and below 1; "
            "the tenure series diverges for r >= 1"
        )
