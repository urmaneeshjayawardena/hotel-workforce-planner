import pytest

from hotel_workforce import seasonality
from hotel_workforce.params import from_rooms


@pytest.mark.parametrize("rooms, december", [(15, 13.5), (60, 54), (150, 135)])
def test_december_rooms_sold_scale_with_the_hotel(rooms, december):
    sold = seasonality.rooms_sold_per_night(from_rooms(rooms))

    assert len(sold) == 12
    assert sold[-1] == pytest.approx(december)


def test_rooms_sold_for_every_month_at_60_rooms():
    sold = seasonality.rooms_sold_per_night(from_rooms(60))

    assert sold == pytest.approx(
        [46.8, 49.2, 42.0, 39.0, 31.2, 28.8, 36.0, 40.8, 33.0, 34.8, 39.6, 54.0]
    )


@pytest.mark.parametrize("rooms", [15, 60, 150])
def test_average_rooms_sold_is_66_percent_of_the_hotel(rooms):
    sold = seasonality.rooms_sold_per_night(from_rooms(rooms))

    assert sum(sold) / 12 == pytest.approx(0.66 * rooms)


def test_monthly_rooms_sold_accepts_custom_occupancy():
    assert seasonality.monthly_rooms_sold(40, [0, 50, 100]) == [0, 20, 40]


@pytest.mark.parametrize("occupancy", [-1, 100.5])
def test_rooms_sold_rejects_occupancy_outside_a_percentage(occupancy):
    with pytest.raises(ValueError):
        seasonality.rooms_sold(60, occupancy)


@pytest.mark.parametrize("rooms", [0, -5])
def test_rooms_sold_rejects_non_positive_rooms(rooms):
    with pytest.raises(ValueError):
        seasonality.rooms_sold(rooms, 50)
