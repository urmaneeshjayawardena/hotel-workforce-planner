"""Command-line report: python -m hotel_workforce --rooms 60"""

import argparse

from . import cost, waiters
from .params import HotelParams, from_rooms

# The trapezoid error is 8A/n^2, under a quarter of a staff-hour at 32 strips
# for every hotel in the problem table.
TRAPEZOID_STRIPS = 32


def build_report(rooms: int) -> str:
    params = from_rooms(rooms)
    return "\n\n".join([_cost_section(params), _waiter_section(params)])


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


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Hotel workforce planner")
    parser.add_argument("--rooms", type=int, default=60, help="number of rooms R")
    args = parser.parse_args(argv)
    print(build_report(args.rooms))


if __name__ == "__main__":
    main()
