# Hotel Workforce Planner

Staffing a hotel is a set of connected guesses. How many housekeepers should be on the
payroll, and how much overtime should cover the rest? How many waiters does the restaurant
need at 7 PM compared with opening time? How often will people leave, and what does
replacing them cost? Which months are busy enough to need temporary staff?

Small hotels usually answer these by habit, and large ones answer them with spreadsheets
that break when the hotel grows. This project answers all four with one model driven by a
single number, **R = the number of rooms**. Change R and every result updates, so the same
code works for a 10-room guesthouse or a 300-room resort.

The full problem statement is in [`docs/Hotel_Problem.pdf`](docs/Hotel_Problem.pdf).

## What it answers

| Question | Maths | Status |
| --- | --- | --- |
| Cheapest mix of regular housekeepers and overtime hours | Differentiation (critical points, discriminant) | Done |
| Waiters needed at each hour, and whether a fixed roster works | Integration | Done |
| How long staff stay and what turnover costs | Geometric series | Done |
| Months that need temporary staff | DFT, Fourier series, DCT | Planned |

See [`BACKLOG.md`](BACKLOG.md) for the full roadmap.

## How the cost model works

Daily cost in thousand LKR, with `x` regular housekeepers and `y` overtime hours:

```
C(x, y) = 2x² + 3y² − 2xy − a·x − b·y + c
a = 2R/3,  b = 2R/5,  c = 8R²/45
```

Setting both partial derivatives to zero gives `x* = (3a + b)/10` and `y* = (a + 2b)/10`.
The discriminant `D = 4·6 − (−2)² = 20` is positive with `Cₓₓ > 0`, so this is a minimum for
every R. Staff come in whole numbers, so the planner then checks the neighbouring whole-number
plans and reports the extra cost of rounding.

## Usage

Requires Python 3.12 or newer.

```bash
python -m pip install -r requirements.txt
python -m hotel_workforce --rooms 60
```

```
Hotel with 60 rooms
  a = 40.00, b = 24.00, c = 640.00
  peak waiters = 15, base = 4, roster = 12

Housekeepers and overtime (thousand LKR per day)
  optimum: x* = 14.40, y* = 8.80, C = 246.40 (minimum, D = 20)
  whole plan: 14 housekeepers, 9 overtime hours, C = 247.00, penalty = 0.60

Waiters across the day (12 hours from opening)
  demand: w(t) = 4 + 11*t(12 - t)/36
  peak: 15.00 waiters at t = 6 (maximum, w'' = -0.611)
  total: 136.00 staff-hours, wage cost LKR 61,200
  roster of 12 is not enough from t = 2.87 to 9.13
  understaffed = 12.53, idle = 20.53 staff-hours (balance ok)
  checks: SymPy 136, quad 136.00, trapezoid (32 strips) 135.91

Staff turnover (expected tenure 1/(1 - r))
  department        r    tenure  terms for 99%
  kitchen        0.70   3.33 yr             13
  front desk     0.80   5.00 yr             21
  housekeeping   0.90  10.00 yr             44
  housekeeping hires: 14.40 x (1 - 0.90) = 1.44 a year, LKR 144,000 at LKR 100,000 per hire
```

The waiter section works out the total staff-hours three ways (closed form, SymPy and
`scipy.integrate.quad`) plus a hand-written trapezoid rule, and checks that
`total − understaffed + idle` comes back to the `12n` hours the roster is paid for.

The turnover section treats years of service as the geometric series
`1 + r + r² + … = 1/(1 − r)`, where `r` is the chance someone stays another year. It only
converges for `|r| < 1`, so a retention rate of 1 or more is rejected. "Terms for 99%" is
the first `n` with `rⁿ ≤ 0.01`, the point where the partial sum `Sₙ` reaches 99% of the
limit. Yearly hires are `x* · (1 − r)` for the housekeepers the cost model recommends.
The problem leaves the cost of one hire open, so the report uses LKR 100,000 as a
placeholder; pass your own figure with `--cost-per-hire`:

```bash
python -m hotel_workforce --rooms 60 --cost-per-hire 150000
```

`--json` prints the same results as JSON, with full precision, for use in other tools:

```bash
python -m hotel_workforce --rooms 60 --json
```

`--config FILE` reads overrides for the defaults from a TOML file. Both settings are
optional, and anything else in the file is reported as an error rather than ignored:

```toml
wage_lkr = 500
occupancy = [80, 84, 72, 66, 50, 45, 62, 70, 55, 60, 68, 92]
```

`wage_lkr` is the waiters' hourly wage behind the daily wage cost, and `occupancy` is
the twelve monthly percentages, January first, that the seasonality section works from.

```bash
python -m hotel_workforce --rooms 60 --config hotel.toml
```

## Tests

```bash
python -m pytest
```

The tests check the code against the worked tables in the problem statement for
R = 15, 60 and 150.

GitHub Actions runs the same suite on Python 3.12 and 3.13 for every push and pull
request.

## Project layout

```
hotel_workforce/
  params.py   parameters derived from R
  cost.py     Section 1: housekeeper and overtime optimisation
  waiters.py  Section 2A: waiter demand curve
  turnover.py Section 2B: staff tenure and turnover
  seasonality.py Section 3: monthly occupancy and rooms sold
  cli.py      command-line report
  config.py   TOML overrides for wage and occupancy
tests/        pytest suite
docs/         original problem statement
```
