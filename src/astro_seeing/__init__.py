"""
Astro Seeing Forecast - Prévisions du seeing astronomique et des nuits claires
"""

from .weather_data import WeatherDataProvider
from .seeing_forecast import SeeingForecaster
from .clear_nights import ClearNightForecaster
from .cn2_model import CN2Calculator, PhysicalSeeingForecaster

__version__ = "0.2.0"
__all__ = [
    "WeatherDataProvider",
    "SeeingForecaster",
    "ClearNightForecaster",
    "CN2Calculator",
    "PhysicalSeeingForecaster"
]
