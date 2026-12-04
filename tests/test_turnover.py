import pytest

from hotel_workforce import turnover


@pytest.mark.parametrize("r, tenure", [(0.7, 10 / 3), (0.8, 5), (0.9, 10), (0, 1)])
def test_expected_tenure_is_the_sum_to_infinity(r, tenure):
    assert turnover.expected_tenure(r) == pytest.approx(tenure)


@pytest.mark.parametrize("r", [0.7, 0.8, 0.9])
def test_expected_tenure_matches_a_long_run_of_terms(r):
    assert sum(r**k for k in range(2000)) == pytest.approx(turnover.expected_tenure(r))


@pytest.mark.parametrize(
    "r, expected",
    [(0, True), (0.9, True), (-0.5, True), (1, False), (1.2, False), (-1, False)],
)
def test_converges_only_inside_the_unit_interval(r, expected):
    assert turnover.converges(r) is expected


@pytest.mark.parametrize("r", [1, 1.5, -0.1])
def test_expected_tenure_rejects_rates_that_are_not_valid_retention(r):
    with pytest.raises(ValueError, match="diverges"):
        turnover.expected_tenure(r)
