"""Command-line report: python -m hotel_workforce --rooms 60"""

import argparse

from . import cost, turnover, waiters
from .params import HotelParams, from_rooms

# The trapezoid error is 8A/n^2, under a quarter of a staff-hour at 32 strips
# for every hotel in the problem table.
TRAPEZOID_STRIPS = 32


def build_report(
    rooms: int, cost_per_hire_lkr: float = turnover.DEFAULT_COST_PER_HIRE_LKR
) -> str:
    params = from_rooms(rooms)
    sections = [
        _cost_section(params),
        _waiter_section(params),
        _turnover_section(params, cost_per_hire_lkr),
    ]
    return "\n\n".join(sections)


def _cost_section(params: HotelParams) -> str:
    optimum = cost.optimise(params)
    plan = cost.best_whole_plan(params)

    lines = [
        f"Hotel with {params.rooms} rooms",
        f"  a = {params.a:.2f}, b = {params.b:.2f}, c = {params.c:.2f}",
        f"  peak waiters = {params.peak_waiters}, base = {params.base_waiters}, "
        f"roster = {params.roster}",
        "",
        "Housekeepers and overtime (thousand LKR per day)",
        f"  optimum: x* = {optimum.x:.2f}, y* = {optimum.y:.2f}, "
        f"C = {optimum.cost:.2f} ({optimum.kind}, D = {optimum.discriminant:g})",
        f"  whole plan: {plan.housekeepers} housekeepers, "
        f"{plan.overtime_hours} overtime hours, C = {plan.cost:.2f}, "
        f"penalty = {plan.penalty:.2f}",
    ]
    return "\n".join(lines)


def _waiter_section(params: HotelParams) -> str:
    peak = waiters.peak(params)
    quad = waiters.quad_staff_hours(params)
    trapezoid = waiters.trapezoid_staff_hours(params, TRAPEZOID_STRIPS)
    balance = "ok" if waiters.staff_hours_balance(params) else "FAILED"

    lines = [
        f"Waiters across the day ({waiters.OPEN_HOURS} hours from opening)",
        f"  demand: w(t) = {waiters.base_demand(params):g} + "
        f"{waiters.amplitude(params):g}*t(12 - t)/36",
        f"  peak: {peak.waiters:.2f} waiters at t = {peak.hour:g} "
        f"({peak.kind}, w'' = {peak.curvature:.3f})",
        f"  total: {waiters.total_staff_hours(params):.2f} staff-hours, "
        f"wage cost LKR {waiters.daily_wage_cost(params):,.0f}",
        f"  {_shortfall_line(params)}",
        f"  understaffed = {waiters.understaffed_hours(params):.2f}, "
        f"idle = {waiters.idle_hours(params):.2f} staff-hours (balance {balance})",
        f"  checks: SymPy {waiters.sympy_staff_hours(params)}, quad {quad.estimate:.2f}, "
        f"trapezoid ({TRAPEZOID_STRIPS} strips) {trapezoid:.2f}",
    ]
    return "\n".join(lines)


def _shortfall_line(params: HotelParams) -> str:
    window = waiters.shortfall_window(params)
    if window is None:
        return f"roster of {params.roster} covers demand all day"
    return (
        f"roster of {params.roster} is not enough from "
        f"t = {window.start:.2f} to {window.end:.2f}"
    )


def _turnover_section(params: HotelParams, cost_per_hire_lkr: float) -> str:
    lines = [
        "Staff turnover (expected tenure 1/(1 - r))",
        f"  {'department':<14}{'r':>5}{'tenure':>10}{'terms for 99%':>15}",
    ]
    for row in turnover.department_tenures():
        lines.append(
            f"  {row.department:<14}{row.retention:>5.2f}"
            f"{row.tenure:>7.2f} yr{row.terms_for_99:>15}"
        )

    housekeeping = turnover.housekeeping_turnover(params, cost_per_hire_lkr=cost_per_hire_lkr)
    lines.append(
        f"  housekeeping hires: {housekeeping.staff:.2f} x (1 - {housekeeping.retention:.2f}) "
        f"= {housekeeping.hires_per_year:.2f} a year, "
        f"LKR {housekeeping.annual_cost_lkr:,.0f} at LKR {cost_per_hire_lkr:,.0f} per hire"
    )
    return "\n".join(lines)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Hotel workforce planner")
    parser.add_argument("--rooms", type=int, default=60, help="number of rooms R")
    parser.add_argument(
        "--cost-per-hire",
        type=float,
        default=turnover.DEFAULT_COST_PER_HIRE_LKR,
        help="cost of replacing one member of staff, in LKR",
    )
    args = parser.parse_args(argv)
    if args.cost_per_hire < 0:
        parser.error("--cost-per-hire must not be negative")
    print(build_report(args.rooms, args.cost_per_hire))


if __name__ == "__main__":
    main()
