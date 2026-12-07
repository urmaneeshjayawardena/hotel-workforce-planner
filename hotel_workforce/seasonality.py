"""Section 3: how demand moves through the year.

Occupancy is given as a percentage for each month, January to December, so the
same twelve values fit a hotel of any size. Rooms sold per night turns them
into a count for this hotel: R * occupancy / 100.
"""

from collections.abc import Iterable

from .params import HotelParams


def rooms_sold(rooms: int, occupancy_percent: float) -> float:
    """Rooms sold on an average night at the given occupancy, R * occupancy/100.

    Kept unrounded, like x*, so later steps can scale staff without
    rounding twice.
    """
    if rooms <= 0:
        raise ValueError("rooms must be a positive integer")
    if not 0 <= occupancy_percent <= 100:
        raise ValueError("occupancy must be a percentage from 0 to 100")
    return rooms * occupancy_percent / 100


def monthly_rooms_sold(rooms: int, occupancy: Iterable[float]) -> list[float]:
    """Rooms sold per night for each month, in the order the occupancy is given."""
    return [rooms_sold(rooms, percent) for percent in occupancy]


def rooms_sold_per_night(params: HotelParams) -> list[float]:
    """Rooms sold per night in each month for this hotel's occupancy data."""
    return monthly_rooms_sold(params.rooms, params.occupancy)
