"""
Exemple d'utilisation avec une localisation personnalisée.

Modifiez les coordonnées pour votre site d'observation.
"""

import sys
sys.path.insert(0, "../src")

from astro_seeing import WeatherDataProvider, SeeingForecaster, ClearNightForecaster


def analyze_site(name: str, latitude: float, longitude: float, elevation: float = 0):
    """
    Analyse les conditions pour un site donné.

    Args:
        name: Nom du site
        latitude: Latitude en degrés décimaux
        longitude: Longitude en degrés décimaux
        elevation: Altitude en mètres
    """
    print(f"\n{'=' * 60}")
    print(f"Analyse pour: {name}")
    print(f"Coordonnées: {latitude:.4f}°, {longitude:.4f}° ({elevation}m)")
    print(f"{'=' * 60}\n")

    # Récupérer les données
    weather = WeatherDataProvider(latitude, longitude, elevation)
    weather_data = weather.get_forecast_data(days=3)

    # Calculer le seeing
    seeing_forecaster = SeeingForecaster(elevation)
    seeing_forecast = seeing_forecaster.calculate_seeing(weather_data)
    summary = seeing_forecaster.generate_summary(seeing_forecast)

    print(f"Seeing moyen: {summary['avg_seeing_arcsec']:.2f}\"")
    print(f"Meilleur seeing: {summary['best_seeing_arcsec']:.2f}\"")
    print(f"Heures utilisables (< 2.5\"): {summary['hours_usable']}h sur {len(seeing_forecast)}h")

    # Analyser les nuits claires
    clear_forecaster = ClearNightForecaster()
    night_quality = clear_forecaster.analyze_night_quality(weather_data)
    prediction = clear_forecaster.predict_clear_nights_count(night_quality, days=3)

    print(f"\nNuits claires: {prediction['clear_nights']}/{prediction['total_nights_analyzed']}")
    print(f"Total heures claires: {prediction['total_clear_hours']:.0f}h")


def main():
    """
    Analysez plusieurs sites pour comparaison.
    """

    # Quelques sites célèbres d'observation
    sites = [
        # Europe
        ("Pic du Midi, France", 42.9369, 0.1411, 2877),
        ("La Palma, Canaries", 28.7606, -17.8931, 2396),

        # Amérique
        ("Mauna Kea, Hawaii", 19.8207, -155.4680, 4205),
        ("Cerro Paranal, Chili", -24.6272, -70.4036, 2635),

        # Exemple : votre localisation
        # Décommentez et modifiez avec vos coordonnées:
        # ("Mon observatoire", 48.8566, 2.3522, 100),
    ]

    print("Analyse comparative de sites d'observation")
    print("=" * 60)

    for site_name, lat, lon, elev in sites:
        try:
            analyze_site(site_name, lat, lon, elev)
        except Exception as e:
            print(f"Erreur pour {site_name}: {e}")

    print(f"\n{'=' * 60}")
    print("Analyse terminée")


if __name__ == "__main__":
    main()
