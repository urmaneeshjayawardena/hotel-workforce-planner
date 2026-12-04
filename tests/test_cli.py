from hotel_workforce.cli import build_report, main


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
