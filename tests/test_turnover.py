import pytest

from hotel_workforce import cost, turnover
from hotel_workforce.params import from_rooms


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


@pytest.mark.parametrize("r", [0.7, 0.8, 0.9])
@pytest.mark.parametrize("n", [1, 2, 5, 20])
def test_partial_sum_formula_matches_adding_the_terms(r, n):
    assert turnover.partial_sum(r, n) == pytest.approx(sum(r**k for k in range(n)))
    assert turnover.partial_sums(r, n)[-1] == pytest.approx(turnover.partial_sum(r, n))


def test_partial_sums_climb_toward_the_limit_without_passing_it():
    sums = turnover.partial_sums(0.8, 50)

    assert sums[:3] == pytest.approx([1, 1.8, 2.44])
    assert all(earlier < later for earlier, later in zip(sums, sums[1:]))
    assert all(s < turnover.expected_tenure(0.8) for s in sums)
    assert sums[-1] == pytest.approx(5, abs=1e-4)


@pytest.mark.parametrize("r, terms", [(0.7, 13), (0.8, 21), (0.9, 44)])
def test_terms_for_99_percent_match_problem_table(r, terms):
    n = turnover.terms_for_share(r)

    assert n == terms
    assert r**n <= 0.01 < r ** (n - 1)
    assert turnover.partial_sum(r, n) >= 0.99 * turnover.expected_tenure(r)


def test_terms_for_share_counts_an_exact_hit_as_enough():
    # 0.1^2 is 0.010000000000000002 in floating point, just above 0.01.
    assert turnover.terms_for_share(0.1) == 2


def test_terms_for_share_with_other_shares_and_no_retention():
    assert turnover.terms_for_share(0.5, share=0.75) == 2
    assert turnover.terms_for_share(0) == 1


@pytest.mark.parametrize("share", [0, 1, 1.5])
def test_terms_for_share_rejects_shares_outside_zero_to_one(share):
    with pytest.raises(ValueError):
        turnover.terms_for_share(0.8, share)


def test_partial_sums_need_at_least_one_term():
    with pytest.raises(ValueError):
        turnover.partial_sum(0.8, 0)
    with pytest.raises(ValueError):
        turnover.partial_sums(0.8, 0)


def test_department_table_matches_problem_statement():
    rows = turnover.department_tenures()

    assert [row.department for row in rows] == ["kitchen", "front desk", "housekeeping"]
    assert [row.retention for row in rows] == [0.70, 0.80, 0.90]
    assert [round(row.tenure, 2) for row in rows] == [3.33, 5.00, 10.00]
    assert [row.terms_for_99 for row in rows] == [13, 21, 44]


def test_department_table_accepts_custom_rates():
    [row] = turnover.department_tenures({"spa": 0.5})

    assert row == turnover.DepartmentTenure("spa", 0.5, 2.0, 7)


def test_yearly_hires_replace_the_share_that_leaves():
    assert turnover.yearly_hires(20, 0.9) == pytest.approx(2)
    assert turnover.yearly_hires(0, 0.7) == 0
    with pytest.raises(ValueError):
        turnover.yearly_hires(-1, 0.8)
    with pytest.raises(ValueError):
        turnover.yearly_hires(10, 1)


def test_housekeeping_example_from_problem_statement():
    result = turnover.housekeeping_turnover(
        from_rooms(60), retention=0.8, cost_per_hire_lkr=50_000
    )

    assert result.staff == pytest.approx(14.4)
    assert result.hires_per_year == pytest.approx(2.88)
    assert round(result.hires_per_year) == 3
    assert result.annual_cost_lkr == pytest.approx(144_000)


@pytest.mark.parametrize("rooms", [15, 60, 150])
def test_housekeeping_defaults_use_housekeeping_retention(rooms):
    params = from_rooms(rooms)
    result = turnover.housekeeping_turnover(params)

    assert result.retention == turnover.DEPARTMENT_RETENTION["housekeeping"]
    assert result.cost_per_hire_lkr == turnover.DEFAULT_COST_PER_HIRE_LKR
    assert result.hires_per_year == pytest.approx(cost.optimise(params).x * 0.1)


def test_turnover_cost_grows_with_the_hotel():
    small, large = (turnover.housekeeping_turnover(from_rooms(r)) for r in (15, 150))

    assert large.annual_cost_lkr == pytest.approx(10 * small.annual_cost_lkr)


def test_negative_cost_per_hire_is_rejected():
    with pytest.raises(ValueError):
        turnover.housekeeping_turnover(from_rooms(60), cost_per_hire_lkr=-1)
