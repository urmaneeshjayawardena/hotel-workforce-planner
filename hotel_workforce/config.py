"""Overrides for the hotel's defaults, read from a TOML file.

    wage_lkr = 500
    occupancy = [80, 84, 72, 66, 50, 45, 62, 70, 55, 60, 68, 92]

Both keys are optional. Occupancy is twelve monthly percentages, January first.
"""

import tomllib
from dataclasses import replace
from pathlib import Path

from .params import HotelParams

MONTHS = 12


class ConfigError(ValueError):
    """A config file that can't be read or holds a value the model can't use."""


def load_overrides(path: str | Path) -> dict:
    try:
        with open(path, "rb") as file:
            raw = tomllib.load(file)
    except OSError as error:
        raise ConfigError(f"cannot read {path}: {error.strerror}") from error
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"{path} is not valid TOML: {error}") from error
    return parse_overrides(raw)


def parse_overrides(raw: dict) -> dict:
    # Unknown keys are refused so a typo like "wages" isn't silently ignored.
    unknown = sorted(set(raw) - {"wage_lkr", "occupancy"})
    if unknown:
        raise ConfigError(f"unknown setting: {', '.join(unknown)}")

    overrides = {}
    if "wage_lkr" in raw:
        overrides["wage_lkr"] = _wage(raw["wage_lkr"])
    if "occupancy" in raw:
        overrides["occupancy"] = _occupancy(raw["occupancy"])
    return overrides


def apply_overrides(params: HotelParams, overrides: dict | None) -> HotelParams:
    return replace(params, **overrides) if overrides else params


def _wage(value) -> float:
    if not _is_number(value) or value <= 0:
        raise ConfigError("wage_lkr must be a positive number")
    return value


def _occupancy(value) -> tuple:
    if not isinstance(value, list) or len(value) != MONTHS:
        raise ConfigError(f"occupancy must list {MONTHS} monthly percentages")
    if not all(_is_number(month) and 0 <= month <= 100 for month in value):
        raise ConfigError("occupancy percentages must be between 0 and 100")
    return tuple(value)


def _is_number(value) -> bool:
    # TOML booleans are Python bools, which are also ints.
    return isinstance(value, int | float) and not isinstance(value, bool)
