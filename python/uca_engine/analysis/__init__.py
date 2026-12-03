"""Analysis: periodicity, still-life detection and statistics series."""

from .periodicity import detect_period, entropy_series, is_still_life, population_series

__all__ = [
    "detect_period",
    "is_still_life",
    "population_series",
    "entropy_series",
]
