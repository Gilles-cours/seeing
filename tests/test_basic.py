"""
Tests basiques pour vérifier le fonctionnement des modules.
"""

import pytest
import sys
sys.path.insert(0, "../src")

from astro_seeing import WeatherDataProvider, SeeingForecaster, ClearNightForecaster
import pandas as pd
import numpy as np


def test_weather_provider_initialization():
    """Test l'initialisation du fournisseur de données météo."""
    provider = WeatherDataProvider(48.8566, 2.3522, 100)
    assert provider.latitude == 48.8566
    assert provider.longitude == 2.3522
    assert provider.elevation == 100


def test_seeing_forecaster_initialization():
    """Test l'initialisation du calculateur de seeing."""
    forecaster = SeeingForecaster(site_elevation=1000)
    assert forecaster.site_elevation == 1000


def test_clear_night_forecaster_initialization():
    """Test l'initialisation du prévisionniste de nuits claires."""
    forecaster = ClearNightForecaster()
    assert forecaster.min_hours_after_sunset == 1.0
    assert forecaster.min_hours_before_sunrise == 1.0


def test_seeing_calculation_with_dummy_data():
    """Test le calcul du seeing avec des données fictives."""
    # Créer des données météo fictives
    dates = pd.date_range(start='2024-01-01', periods=24, freq='H')
    dummy_data = pd.DataFrame({
        'temperature_2m': np.random.uniform(10, 20, 24),
        'relativehumidity_2m': np.random.uniform(40, 70, 24),
        'cloudcover': np.random.uniform(0, 50, 24),
        'windspeed_10m': np.random.uniform(5, 15, 24),
        'windspeed_80m': np.random.uniform(10, 30, 24),
    }, index=dates)

    forecaster = SeeingForecaster()
    result = forecaster.calculate_seeing(dummy_data)

    # Vérifications
    assert 'seeing_arcsec' in result.columns
    assert 'seeing_quality' in result.columns
    assert 'quality_score' in result.columns
    assert len(result) == 24
    assert (result['seeing_arcsec'] >= 0.3).all()
    assert (result['seeing_arcsec'] <= 6.0).all()
    assert (result['quality_score'] >= 0).all()
    assert (result['quality_score'] <= 100).all()


def test_clear_night_analysis_with_dummy_data():
    """Test l'analyse des nuits claires avec des données fictives."""
    dates = pd.date_range(start='2024-01-01', periods=48, freq='H')
    dummy_data = pd.DataFrame({
        'cloudcover': np.random.uniform(0, 100, 48),
        'relativehumidity_2m': np.random.uniform(30, 90, 48),
        'windspeed_10m': np.random.uniform(0, 40, 48),
        'surface_pressure': np.random.uniform(1000, 1020, 48),
    }, index=dates)

    forecaster = ClearNightForecaster()
    result = forecaster.analyze_night_quality(dummy_data)

    # Vérifications
    assert 'night_quality_score' in result.columns
    assert 'is_clear' in result.columns
    assert 'cloud_score' in result.columns
    assert len(result) == 48
    assert (result['night_quality_score'] >= 0).all()
    assert (result['night_quality_score'] <= 100).all()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
