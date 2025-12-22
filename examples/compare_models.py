"""
Comparaison entre le modèle empirique et le modèle physique CN².

Ce script compare les deux approches pour comprendre leurs différences.
"""

import sys
sys.path.insert(0, "../src")

from astro_seeing import (
    WeatherDataProvider,
    SeeingForecaster,
    PhysicalSeeingForecaster
)
import pandas as pd


def main():
    # Configuration
    LATITUDE = 42.9369   # Pic du Midi
    LONGITUDE = 0.1411
    ELEVATION = 2877

    print("=" * 70)
    print("Comparaison : Modèle Empirique vs Modèle Physique CN²")
    print("=" * 70)

    # Récupérer les données
    print("\n📡 Récupération des données météorologiques...")
    weather = WeatherDataProvider(LATITUDE, LONGITUDE, ELEVATION)
    weather_data = weather.get_forecast_data(days=3)
    print(f"✓ {len(weather_data)} heures de données\n")

    # Modèle empirique
    print("🔧 Calcul avec modèle empirique...")
    empirical = SeeingForecaster(site_elevation=ELEVATION)
    empirical_forecast = empirical.calculate_seeing(weather_data)
    empirical_summary = empirical.generate_summary(empirical_forecast)

    # Modèle physique
    print("🔬 Calcul avec modèle physique CN²...")
    physical = PhysicalSeeingForecaster(site_elevation=ELEVATION, wavelength=0.5e-6)
    physical_forecast = physical.calculate_seeing(weather_data)
    physical_summary = physical.generate_summary(physical_forecast)

    # Comparaison
    print("\n" + "=" * 70)
    print("📊 COMPARAISON DES RÉSULTATS")
    print("=" * 70)

    print(f"\n{'Métrique':<30} {'Empirique':<20} {'Physique (CN²)':<20}")
    print("-" * 70)

    print(f"{'Seeing moyen':<30} "
          f"{empirical_summary['avg_seeing_arcsec']:>6.2f}\"            "
          f"{physical_summary['avg_seeing_arcsec']:>6.2f}\"")

    print(f"{'Seeing médian':<30} "
          f"{'N/A':<20} "
          f"{physical_summary['median_seeing_arcsec']:>6.2f}\"")

    print(f"{'Meilleur seeing':<30} "
          f"{empirical_summary['best_seeing_arcsec']:>6.2f}\"            "
          f"{physical_summary['best_seeing_arcsec']:>6.2f}\"")

    print(f"{'Pire seeing':<30} "
          f"{empirical_summary['worst_seeing_arcsec']:>6.2f}\"            "
          f"{physical_summary['worst_seeing_arcsec']:>6.2f}\"")

    print(f"\n{'Heures excellentes (<0.8\")':<30} "
          f"{empirical_summary['hours_excellent']:>6}h              "
          f"{physical_summary['hours_excellent']:>6}h")

    print(f"{'Heures utilisables (<2.5\")':<30} "
          f"{empirical_summary['hours_usable']:>6}h              "
          f"{physical_summary['hours_usable']:>6}h")

    # Différences
    diff_avg = abs(empirical_summary['avg_seeing_arcsec'] - physical_summary['avg_seeing_arcsec'])
    diff_pct = (diff_avg / empirical_summary['avg_seeing_arcsec']) * 100

    print(f"\n📈 Différence moyenne: {diff_avg:.2f}\" ({diff_pct:.1f}%)")

    # Graphique temporel des 48 premières heures
    print("\n" + "=" * 70)
    print("📅 ÉVOLUTION TEMPORELLE (premières 48h)")
    print("=" * 70)

    next_48h = min(48, len(weather_data))

    print(f"\n{'Heure':<20} {'Empirique':<12} {'Physique':<12} {'Δ':<10}")
    print("-" * 70)

    for i in range(0, next_48h, 6):  # Toutes les 6 heures
        idx = empirical_forecast.index[i]
        emp_seeing = empirical_forecast.loc[idx, "seeing_arcsec"]
        phys_seeing = physical_forecast.loc[idx, "seeing_arcsec"]
        diff = phys_seeing - emp_seeing

        sign = "+" if diff > 0 else ""
        print(f"{idx.strftime('%Y-%m-%d %H:%M'):<20} "
              f"{emp_seeing:>5.2f}\"       "
              f"{phys_seeing:>5.2f}\"       "
              f"{sign}{diff:>5.2f}\"")

    # Analyse
    print("\n" + "=" * 70)
    print("💡 ANALYSE")
    print("=" * 70)

    print("\n🔧 Modèle Empirique:")
    print("  • Basé sur des pondérations estimées")
    print("  • Plus simple et rapide à calculer")
    print("  • Bon pour une première approximation")
    print("  • Peut nécessiter une calibration locale")

    print("\n🔬 Modèle Physique (CN²):")
    print("  • Basé sur la théorie de Kolmogorov")
    print("  • Utilise le paramètre de Fried (r₀)")
    print("  • Plus rigoureux scientifiquement")
    print("  • Fournit des informations sur les couches atmosphériques")
    print("  • Permet de comprendre l'origine de la turbulence")

    print("\n📊 Recommandation:")
    if diff_pct < 20:
        print(f"  ✓ Les deux modèles sont cohérents (écart {diff_pct:.1f}%)")
        print("  → Utiliser le modèle physique pour plus de détails")
        print("  → Utiliser le modèle empirique pour des prévisions rapides")
    else:
        print(f"  ⚠️  Écart significatif entre les modèles ({diff_pct:.1f}%)")
        print("  → Le modèle physique est plus fiable théoriquement")
        print("  → Considérer une calibration du modèle empirique")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
