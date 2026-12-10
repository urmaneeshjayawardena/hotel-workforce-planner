import pytest

from hotel_workforce.config import ConfigError, apply_overrides, load_overrides, parse_overrides
from hotel_workforce.params import DEFAULT_OCCUPANCY, DEFAULT_WAGE_LKR, from_rooms

BUSY_YEAR = [80, 84, 72, 66, 50, 45, 62, 70, 55, 60, 68, 92]


def write(tmp_path, text):
    path = tmp_path / "hotel.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_loads_wage_and_occupancy(tmp_path):
    path = write(tmp_path, f"wage_lkr = 500\noccupancy = {BUSY_YEAR}\n")

    assert load_overrides(path) == {"wage_lkr": 500, "occupancy": tuple(BUSY_YEAR)}


def test_every_setting_is_optional(tmp_path):
    assert load_overrides(write(tmp_path, "")) == {}
    assert load_overrides(write(tmp_path, "wage_lkr = 475.5")) == {"wage_lkr": 475.5}


def test_overrides_replace_only_what_they_name():
    params = apply_overrides(from_rooms(60), {"wage_lkr": 500})

    assert params.wage_lkr == 500
    assert params.occupancy == DEFAULT_OCCUPANCY
    assert params.roster == from_rooms(60).roster


def test_no_overrides_leaves_the_defaults():
    assert apply_overrides(from_rooms(60), None) == from_rooms(60)
    assert from_rooms(60).wage_lkr == DEFAULT_WAGE_LKR


@pytest.mark.parametrize(
    "raw, message",
    [
        ({"wages": 500}, "unknown setting: wages"),
        ({"wage_lkr": 0}, "wage_lkr must be a positive number"),
        ({"wage_lkr": "500"}, "wage_lkr must be a positive number"),
        ({"wage_lkr": True}, "wage_lkr must be a positive number"),
        ({"occupancy": BUSY_YEAR[:11]}, "occupancy must list 12 monthly percentages"),
        ({"occupancy": "high"}, "occupancy must list 12 monthly percentages"),
        ({"occupancy": BUSY_YEAR[:11] + [101]}, "between 0 and 100"),
        ({"occupancy": BUSY_YEAR[:11] + [-1]}, "between 0 and 100"),
        ({"occupancy": BUSY_YEAR[:11] + ["90"]}, "between 0 and 100"),
    ],
)
def test_bad_values_are_rejected_with_a_clear_message(raw, message):
    with pytest.raises(ConfigError, match=message):
        parse_overrides(raw)


def test_missing_file_and_bad_toml_are_config_errors(tmp_path):
    with pytest.raises(ConfigError, match="cannot read"):
        load_overrides(tmp_path / "missing.toml")
    with pytest.raises(ConfigError, match="not valid TOML"):
        load_overrides(write(tmp_path, "wage_lkr = "))
