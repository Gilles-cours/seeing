"""
Exemple d'exportation des données vers CSV pour analyse ultérieure.
"""

import sys
sys.path.insert(0, "../src")

from astro_seeing import WeatherDataProvider, SeeingForecaster, ClearNightForecaster
import pandas as pd
from datetime import datetime


def export_forecast_data(latitude: float, longitude: float, elevation: float, days: int = 7):
    """
    Exporte les prévisions vers des fichiers CSV.
    """
    print(f"Exportation des prévisions pour {days} jours...")

    # Récupérer les données
    weather = WeatherDataProvider(latitude, longitude, elevation)
    weather_data = weather.get_forecast_data(days=days)

    # Calculer seeing et nuits claires
    seeing_forecaster = SeeingForecaster(elevation)
    seeing_forecast = seeing_forecaster.calculate_seeing(weather_data)

    clear_forecaster = ClearNightForecaster()
    night_quality = clear_forecaster.analyze_night_quality(weather_data)

    # Combiner toutes les données
    combined = pd.concat([
        weather_data,
        seeing_forecast,
        night_quality
    ], axis=1)

    # Créer un nom de fichier avec timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"forecast_{timestamp}.csv"

    # Exporter
    combined.to_csv(filename)
    print(f"✓ Données exportées vers: {filename}")
    print(f"  Colonnes: {len(combined.columns)}")
    print(f"  Lignes: {len(combined)}")

    # Exporter aussi le résumé journalier
    summary_filename = f"daily_summary_{timestamp}.csv"
    daily_summary = clear_forecaster.get_clear_nights_summary(night_quality)
    daily_summary.to_csv(summary_filename, index=False)
    print(f"✓ Résumé journalier exporté vers: {summary_filename}")

    return filename, summary_filename


def main():
    # Configuration
    LATITUDE = 42.9369   # Pic du Midi
    LONGITUDE = 0.1411
    ELEVATION = 2877

    try:
        forecast_file, summary_file = export_forecast_data(
            LATITUDE, LONGITUDE, ELEVATION, days=7
        )

        print("\nFichiers créés avec succès!")
        print(f"  1. {forecast_file} - Données horaires complètes")
        print(f"  2. {summary_file} - Résumé journalier")

    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
