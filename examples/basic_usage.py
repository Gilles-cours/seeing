"""
Exemple d'utilisation basique du système de prévision astronomique.

Cet exemple montre comment :
1. Récupérer les données météorologiques
2. Calculer les prévisions de seeing
3. Analyser les nuits claires
4. Afficher les résultats
"""

import sys
sys.path.insert(0, "../src")

from astro_seeing import WeatherDataProvider, SeeingForecaster, ClearNightForecaster
import pandas as pd


def main():
    # Configuration du site d'observation
    # Exemple: Observatoire du Pic du Midi (France)
    LATITUDE = 42.9369
    LONGITUDE = 0.1411
    ELEVATION = 2877  # mètres

    print("=" * 60)
    print("Prévisions Astronomiques - Seeing et Nuits Claires")
    print("=" * 60)
    print(f"Site: Lat={LATITUDE}, Lon={LONGITUDE}, Alt={ELEVATION}m\n")

    # 1. Récupérer les données météorologiques
    print("📡 Récupération des données météorologiques...")
    weather_provider = WeatherDataProvider(
        latitude=LATITUDE,
        longitude=LONGITUDE,
        elevation=ELEVATION
    )

    try:
        # Obtenir 7 jours de prévisions
        weather_data = weather_provider.get_forecast_data(days=7)
        print(f"✓ Données récupérées: {len(weather_data)} heures de prévisions\n")

        # 2. Calculer le seeing
        print("🔭 Calcul des prévisions de seeing...")
        seeing_forecaster = SeeingForecaster(site_elevation=ELEVATION)
        seeing_forecast = seeing_forecaster.calculate_seeing(weather_data)

        # Afficher le résumé du seeing
        summary = seeing_forecaster.generate_summary(seeing_forecast)
        print(f"\n📊 Résumé du Seeing (7 jours):")
        print(f"  • Seeing moyen: {summary['avg_seeing_arcsec']:.2f}\"")
        print(f"  • Meilleur seeing: {summary['best_seeing_arcsec']:.2f}\" "
              f"le {summary['best_time'].strftime('%Y-%m-%d %H:%M')}")
        print(f"  • Pire seeing: {summary['worst_seeing_arcsec']:.2f}\"")
        print(f"  • Score qualité moyen: {summary['avg_quality_score']:.1f}/100")
        print(f"\n  Heures par qualité:")
        print(f"  • Excellent (<0.8\"): {summary['hours_excellent']}h")
        print(f"  • Très bon (0.8-1.2\"): {summary['hours_very_good']}h")
        print(f"  • Bon (1.2-1.8\"): {summary['hours_good']}h")
        print(f"  • Utilisable (<2.5\"): {summary['hours_usable']}h")

        # Trouver les meilleures périodes d'observation
        best_periods = seeing_forecaster.get_best_observing_times(
            seeing_forecast,
            max_seeing_arcsec=2.0,
            min_duration_hours=3
        )

        if len(best_periods) > 0:
            print(f"\n🌟 Meilleures périodes d'observation (seeing < 2.0\"):")
            for i, period in best_periods.iterrows():
                print(f"  • {period['start'].strftime('%Y-%m-%d %H:%M')} → "
                      f"{period['end'].strftime('%H:%M')} "
                      f"({period['duration_hours']:.0f}h, seeing moy: {period['avg_seeing']:.2f}\")")

        # 3. Analyser les nuits claires
        print("\n🌙 Analyse des nuits claires...")
        clear_night_forecaster = ClearNightForecaster()
        night_quality = clear_night_forecaster.analyze_night_quality(weather_data)

        # Résumé des nuits claires
        clear_nights_summary = clear_night_forecaster.get_clear_nights_summary(
            night_quality,
            min_quality_score=60,
            min_consecutive_hours=4
        )

        print(f"\n📊 Résumé des Nuits Claires:")
        for _, night in clear_nights_summary.iterrows():
            status = "✓ Excellente" if night["avg_quality_score"] >= 85 else \
                     "✓ Bonne" if night["is_observing_night"] else \
                     "~ Partielle" if night["clear_hours"] > 0 else \
                     "✗ Nuageux"

            print(f"  {night['date']}: {status} "
                  f"({night['clear_hours']:.0f}h claires, "
                  f"score: {night['avg_quality_score']:.0f}/100, "
                  f"nuages: {night['avg_cloudcover']:.0f}%)")

        # Prédiction globale
        prediction = clear_night_forecaster.predict_clear_nights_count(
            night_quality,
            days=7,
            min_quality_score=60,
            min_clear_hours=4
        )

        print(f"\n📈 Statistiques sur 7 jours:")
        print(f"  • Nuits complètement claires: {prediction['clear_nights']}/{prediction['total_nights_analyzed']} "
              f"({prediction['clear_night_percentage']:.0f}%)")
        print(f"  • Nuits partiellement claires: {prediction['partially_clear_nights']}")
        print(f"  • Nuits nuageuses: {prediction['cloudy_nights']}")
        print(f"  • Total heures claires: {prediction['total_clear_hours']:.0f}h")
        print(f"  • Moyenne heures claires/nuit: {prediction['avg_clear_hours_per_night']:.1f}h")

        if prediction['best_nights']:
            print(f"\n🏆 Meilleures nuits:")
            for night in prediction['best_nights']:
                print(f"  • {night['date']}: score {night['avg_quality_score']:.0f}/100, "
                      f"{night['clear_hours']:.0f}h claires")

        # 4. Afficher les prévisions horaires des prochaines 24h
        print("\n" + "=" * 60)
        print("Prévisions détaillées - Prochaines 24 heures")
        print("=" * 60)

        next_24h = seeing_forecast.head(24)
        print(f"\n{'Heure':<20} {'Seeing':<12} {'Qualité':<15} {'Score Nuit':<12} {'Nuages':<10}")
        print("-" * 70)

        for idx in next_24h.index[:24]:
            seeing = next_24h.loc[idx, "seeing_arcsec"]
            quality = next_24h.loc[idx, "seeing_quality"]
            night_score = night_quality.loc[idx, "night_quality_score"] if idx in night_quality.index else 0
            clouds = night_quality.loc[idx, "cloudcover"] if idx in night_quality.index else 0

            print(f"{idx.strftime('%Y-%m-%d %H:%M'):<20} "
                  f"{seeing:>5.2f}\"       "
                  f"{quality:<15} "
                  f"{night_score:>5.0f}/100     "
                  f"{clouds:>5.0f}%")

    except ConnectionError as e:
        print(f"❌ Erreur de connexion: {e}")
        print("Vérifiez votre connexion internet.")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
