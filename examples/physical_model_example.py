"""
Exemple d'utilisation du modèle physique basé sur CN².

Ce modèle est plus rigoureux scientifiquement car il calcule :
1. CN² (constante de structure de l'indice de réfraction)
2. r₀ (paramètre de Fried)
3. Seeing FWHM à partir de r₀

Comparé au modèle empirique, cette approche suit la vraie physique
de la turbulence optique atmosphérique.
"""

import sys
sys.path.insert(0, "../src")

from astro_seeing import WeatherDataProvider, PhysicalSeeingForecaster
import pandas as pd


def main():
    # Configuration du site d'observation
    LATITUDE = 42.9369   # Pic du Midi, France
    LONGITUDE = 0.1411
    ELEVATION = 2877     # mètres

    # Paramètres du télescope et observation
    WAVELENGTH = 0.5e-6  # 500 nm (lumière verte)
    TELESCOPE_DIAMETER = 0.2  # 20 cm

    print("=" * 70)
    print("Prévision de Seeing - Modèle Physique CN²")
    print("=" * 70)
    print(f"Site: Pic du Midi")
    print(f"Coordonnées: {LATITUDE}°N, {LONGITUDE}°E, {ELEVATION}m")
    print(f"Longueur d'onde: {WAVELENGTH*1e9:.0f} nm")
    print(f"Télescope: {TELESCOPE_DIAMETER*100:.0f} cm\n")

    # 1. Récupérer les données météo
    print("📡 Récupération des données météorologiques...")
    weather_provider = WeatherDataProvider(LATITUDE, LONGITUDE, ELEVATION)

    try:
        weather_data = weather_provider.get_forecast_data(days=7)
        print(f"✓ {len(weather_data)} heures de données récupérées\n")

        # 2. Calculer le seeing avec le modèle physique
        print("🔬 Calcul du seeing avec modèle physique CN²...")
        physical_forecaster = PhysicalSeeingForecaster(
            site_elevation=ELEVATION,
            wavelength=WAVELENGTH,
            telescope_diameter=TELESCOPE_DIAMETER
        )

        seeing_forecast = physical_forecaster.calculate_seeing(weather_data)
        summary = physical_forecaster.generate_summary(seeing_forecast)

        # 3. Afficher les résultats
        print("\n" + "=" * 70)
        print("📊 RÉSUMÉ DES PRÉVISIONS (7 jours)")
        print("=" * 70)

        print("\n🔭 Paramètres de Seeing:")
        print(f"  • Seeing moyen:    {summary['avg_seeing_arcsec']:.2f}\"")
        print(f"  • Seeing médian:   {summary['median_seeing_arcsec']:.2f}\"")
        print(f"  • Meilleur seeing: {summary['best_seeing_arcsec']:.2f}\" "
              f"le {summary['best_time'].strftime('%Y-%m-%d %H:%M')}")
        print(f"  • Pire seeing:     {summary['worst_seeing_arcsec']:.2f}\"")

        print(f"\n📐 Paramètre de Fried (r₀):")
        print(f"  • r₀ moyen:    {summary['avg_r0_cm']:.1f} cm")
        print(f"  • r₀ maximum:  {summary['best_r0_cm']:.1f} cm (meilleur seeing)")
        print(f"  • Note: r₀ > {TELESCOPE_DIAMETER*100:.0f} cm = télescope limité par optique")
        print(f"          r₀ < {TELESCOPE_DIAMETER*100:.0f} cm = télescope limité par atmosphère")

        print(f"\n🌪️  Turbulence Atmosphérique (CN²):")
        print(f"  • CN² surface moyen: {summary['avg_cn2_surface']:.2e} m^(-2/3)")
        print(f"  • Note: CN² mesure l'intensité de la turbulence optique")

        print(f"\n⏱️  Heures d'observation par qualité:")
        print(f"  • Excellent (<0.8\"):  {summary['hours_excellent']}h")
        print(f"  • Très bon (0.8-1.2\"): {summary['hours_very_good']}h")
        print(f"  • Bon (1.2-1.8\"):     {summary['hours_good']}h")
        print(f"  • Utilisable (<2.5\"): {summary['hours_usable']}h / {len(seeing_forecast)}h")

        # 4. Détails des prochaines 24 heures
        print("\n" + "=" * 70)
        print("📅 PRÉVISIONS DÉTAILLÉES - Prochaines 24 heures")
        print("=" * 70)

        next_24h = seeing_forecast.head(24)

        print(f"\n{'Heure':<20} {'Seeing':<10} {'r₀':<10} {'CN² surf':<12} {'Qualité':<15}")
        print("-" * 70)

        for idx in next_24h.index[:24]:
            seeing = next_24h.loc[idx, "seeing_arcsec"]
            r0 = next_24h.loc[idx, "r0_cm"]
            cn2 = next_24h.loc[idx, "cn2_surface"]
            quality = next_24h.loc[idx, "seeing_quality"]

            print(f"{idx.strftime('%Y-%m-%d %H:%M'):<20} "
                  f"{seeing:>5.2f}\"     "
                  f"{r0:>5.1f} cm   "
                  f"{cn2:>8.2e}   "
                  f"{quality:<15}")

        # 5. Analyse physique
        print("\n" + "=" * 70)
        print("🔬 ANALYSE PHYSIQUE")
        print("=" * 70)

        # Trouver la meilleure période
        best_idx = seeing_forecast["seeing_arcsec"].idxmin()
        best_period = seeing_forecast.loc[best_idx]

        print(f"\nMeilleure période: {best_idx.strftime('%Y-%m-%d %H:%M')}")
        print(f"  Seeing:           {best_period['seeing_arcsec']:.2f}\"")
        print(f"  r₀:               {best_period['r0_cm']:.1f} cm")
        print(f"  CN² surface:      {best_period['cn2_surface']:.2e} m^(-2/3)")
        print(f"  CN² boundary:     {best_period['cn2_boundary']:.2e} m^(-2/3)")
        print(f"  CN² free atm:     {best_period['cn2_free_atmosphere']:.2e} m^(-2/3)")

        # Contribution de chaque couche
        total_turbulence = (
            best_period['cn2_surface'] * 200 +
            best_period['cn2_boundary'] * 1800 +
            best_period['cn2_free_atmosphere'] * 8000
        )

        contrib_surface = (best_period['cn2_surface'] * 200) / total_turbulence * 100
        contrib_boundary = (best_period['cn2_boundary'] * 1800) / total_turbulence * 100
        contrib_free = (best_period['cn2_free_atmosphere'] * 8000) / total_turbulence * 100

        print(f"\n📊 Contribution de chaque couche atmosphérique:")
        print(f"  Surface (0-200m):       {contrib_surface:5.1f}%")
        print(f"  Boundary layer (0-2km): {contrib_boundary:5.1f}%")
        print(f"  Troposphère (2-10km):   {contrib_free:5.1f}%")

        # Interprétation
        print(f"\n💡 Interprétation:")
        if best_period['seeing_arcsec'] < 1.0:
            print("  ✓ Conditions EXCEPTIONNELLES pour l'imagerie haute résolution")
            print("  ✓ Idéal pour planétaire, doubles serrées, détails lunaires")
        elif best_period['seeing_arcsec'] < 1.5:
            print("  ✓ EXCELLENTES conditions pour l'observation")
            print("  ✓ Bon pour planétaire et photométrie stellaire")
        elif best_period['seeing_arcsec'] < 2.0:
            print("  ✓ BONNES conditions générales")
            print("  ✓ Convient pour la plupart des observations")
        elif best_period['seeing_arcsec'] < 2.5:
            print("  ~ Conditions MOYENNES")
            print("  ~ Préférer le ciel profond à l'imagerie planétaire")
        else:
            print("  ✗ Conditions MÉDIOCRES")
            print("  ✗ Seeing dégradé, observation difficile")

        if best_period['r0_cm'] > TELESCOPE_DIAMETER * 100:
            print(f"\n  ℹ️  r₀ ({best_period['r0_cm']:.1f} cm) > diamètre télescope "
                  f"({TELESCOPE_DIAMETER*100:.0f} cm)")
            print("     → Résolution limitée par l'optique du télescope")
        else:
            print(f"\n  ⚠️  r₀ ({best_period['r0_cm']:.1f} cm) < diamètre télescope "
                  f"({TELESCOPE_DIAMETER*100:.0f} cm)")
            print("     → Résolution limitée par la turbulence atmosphérique")
            print(f"     → Résolution effective ≈ λ/r₀ = {best_period['seeing_arcsec']:.2f}\"")

    except ConnectionError as e:
        print(f"❌ Erreur de connexion: {e}")
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 70)
    print("Analyse terminée")
    print("=" * 70)


if __name__ == "__main__":
    main()
