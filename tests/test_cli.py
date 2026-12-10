import json

import pytest

from hotel_workforce.cli import build_report, build_report_data, main


def test_report_shows_optimum_and_whole_plan():
    report = build_report(60)

    assert "Hotel with 60 rooms" in report
    assert "x* = 14.40, y* = 8.80" in report
    assert "14 housekeepers, 9 overtime hours" in report


def test_main_prints_report(capsys):
    main(["--rooms", "15"])

    assert "Hotel with 15 rooms" in capsys.readouterr().out


def test_report_shows_waiter_section_from_problem_table():
    report = build_report(60)

    assert "Waiters across the day (12 hours from opening)" in report
    assert "w(t) = 4 + 11*t(12 - t)/36" in report
    assert "peak: 15.00 waiters at t = 6 (maximum" in report
    assert "total: 136.00 staff-hours, wage cost LKR 61,200" in report
    assert "roster of 12 is not enough from t = 2.87 to 9.13" in report
    assert "understaffed = 12.53, idle = 20.53 staff-hours (balance ok)" in report
    assert "checks: SymPy 136, quad 136.00, trapezoid (32 strips) 135.91" in report


def test_report_says_when_the_roster_always_covers_demand():
    assert "roster of 1 covers demand all day" in build_report(4)


def test_waiter_section_follows_housekeeping_after_a_blank_line():
    report = build_report(15)

    assert report.index("Housekeepers and overtime") < report.index("Waiters across the day")
    assert "\n\nWaiters across the day" in report


def test_report_shows_department_tenure_table():
    report = build_report(60)

    assert "Staff turnover (expected tenure 1/(1 - r))" in report
    assert "kitchen        0.70   3.33 yr             13" in report
    assert "front desk     0.80   5.00 yr             21" in report
    assert "housekeeping   0.90  10.00 yr             44" in report


def test_report_shows_housekeeping_hires_and_cost():
    report = build_report(60, cost_per_hire_lkr=50_000)

    assert (
        "housekeeping hires: 14.40 x (1 - 0.90) = 1.44 a year, "
        "LKR 72,000 at LKR 50,000 per hire"
    ) in report


def test_cost_per_hire_option_reaches_the_report(capsys):
    main(["--rooms", "60", "--cost-per-hire", "200000"])

    assert "LKR 288,000 at LKR 200,000 per hire" in capsys.readouterr().out


def test_negative_cost_per_hire_is_a_usage_error(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--cost-per-hire", "-5"])

    assert exit_info.value.code == 2
    assert "--cost-per-hire must not be negative" in capsys.readouterr().err


def test_report_data_matches_the_problem_table():
    data = build_report_data(60)

    assert data["rooms"] == 60
    assert data["parameters"]["roster"] == 12
    assert data["housekeeping"]["optimum"]["x"] == pytest.approx(14.4)
    assert data["housekeeping"]["whole_plan"]["housekeepers"] == 14
    assert data["waiters"]["total_staff_hours"] == 136
    assert data["waiters"]["daily_wage_cost_lkr"] == 61_200
    assert data["waiters"]["shortfall"]["start"] == pytest.approx(2.87, abs=0.005)
    assert data["waiters"]["understaffed_hours"] == pytest.approx(12.53, abs=0.005)
    assert data["waiters"]["balance_ok"] is True
    assert data["waiters"]["checks"]["sympy"] == "136"
    assert [row["terms_for_99"] for row in data["turnover"]["departments"]] == [13, 21, 44]


def test_report_data_turnover_follows_cost_per_hire():
    housekeeping = build_report_data(60, cost_per_hire_lkr=50_000)["turnover"]["housekeeping"]

    assert housekeeping["hires_per_year"] == pytest.approx(1.44)
    assert housekeeping["annual_cost_lkr"] == pytest.approx(72_000)


def test_report_data_has_no_shortfall_when_the_roster_covers_the_day():
    assert build_report_data(4)["waiters"]["shortfall"] is None


def test_json_option_prints_the_report_data(capsys):
    main(["--rooms", "150", "--json"])

    printed = json.loads(capsys.readouterr().out)
    assert printed == json.loads(json.dumps(build_report_data(150)))


def test_config_wage_changes_the_waiter_cost(tmp_path, capsys):
    config = tmp_path / "hotel.toml"
    config.write_text("wage_lkr = 500\n", encoding="utf-8")

    main(["--rooms", "60", "--config", str(config)])

    assert "wage cost LKR 68,000" in capsys.readouterr().out


def test_config_occupancy_reaches_the_json_report(tmp_path, capsys):
    config = tmp_path / "hotel.toml"
    config.write_text(f"occupancy = {[50] * 11 + [100]}\n", encoding="utf-8")

    main(["--json", "--config", str(config)])

    assert json.loads(capsys.readouterr().out)["parameters"]["occupancy"][-1] == 100


def test_bad_config_is_a_usage_error(tmp_path, capsys):
    config = tmp_path / "hotel.toml"
    config.write_text("wages = 500\n", encoding="utf-8")

    with pytest.raises(SystemExit) as exit_info:
        main(["--config", str(config)])

    assert exit_info.value.code == 2
    assert "unknown setting: wages" in capsys.readouterr().err
