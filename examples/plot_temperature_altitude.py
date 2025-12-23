"""
Fonction pour tracer le profil vertical de température depuis un fichier WRF.
Exemple spécifique : Brunissard, 21 décembre 2025 à minuit UTC.
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
from astro_seeing import WRFTemperatureProvider


def plot_temperature_profile(
    wrf_file: str,
    latitude: float,
    longitude: float,
    datetime_obj: datetime,
    max_altitude: float = 20000,
    site_name: str = "Site",
    site_altitude: Optional[float] = None,
    output_file: Optional[str] = None,
    show_plot: bool = True
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Trace le profil vertical de température depuis un fichier WRF.

    Args:
        wrf_file: Chemin vers le fichier WRF NetCDF
        latitude: Latitude du site en degrés décimaux
        longitude: Longitude du site en degrés décimaux
        datetime_obj: Date et heure de l'extraction
        max_altitude: Altitude maximale en mètres (défaut: 20 km)
        site_name: Nom du site pour le titre
        site_altitude: Altitude du site (pour marquer sur le graphique)
        output_file: Nom du fichier de sortie (optionnel)
        show_plot: Afficher le graphique (défaut: True)

    Returns:
        Tuple (altitudes, températures) en (mètres, Celsius)

    Example:
        >>> altitudes, temps = plot_temperature_profile(
        ...     wrf_file='wrfout_d01_2025-12-21_00:00:00',
        ...     latitude=44.85,
        ...     longitude=6.62,
        ...     datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
        ...     site_name='Brunissard',
        ...     site_altitude=1700
        ... )
    """
    # Vérifier que le fichier existe
    if not Path(wrf_file).exists():
        raise FileNotFoundError(
            f"Fichier WRF non trouvé: {wrf_file}\n"
            f"Veuillez fournir un fichier WRF valide."
        )

    print(f"\n{'='*70}")
    print(f"EXTRACTION DU PROFIL VERTICAL DE TEMPÉRATURE")
    print(f"{'='*70}")
    print(f"Site           : {site_name}")
    print(f"Coordonnées    : {latitude:.4f}°N, {longitude:.4f}°E")
    if site_altitude:
        print(f"Altitude site  : {site_altitude:.0f} m")
    print(f"Date/Heure UTC : {datetime_obj.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Altitude max   : {max_altitude:.0f} m")
    print(f"Fichier WRF    : {wrf_file}")
    print(f"{'='*70}\n")

    # Extraire le profil vertical avec WRF
    print("Extraction des données WRF...")
    with WRFTemperatureProvider(wrf_file, backend='wrf-python') as wrf:
        altitudes, temperatures = wrf.get_temperature_profile(
            latitude=latitude,
            longitude=longitude,
            datetime_obj=datetime_obj,
            max_altitude=max_altitude
        )

    # Convertir températures en Celsius
    temps_celsius = temperatures - 273.15

    print(f"✓ Profil extrait : {len(altitudes)} niveaux verticaux")
    print(f"  Altitude min   : {altitudes[0]:.0f} m")
    print(f"  Altitude max   : {altitudes[-1]:.0f} m")
    print(f"  Temp. au sol   : {temps_celsius[0]:.1f} °C")
    print(f"  Temp. en alt.  : {temps_celsius[-1]:.1f} °C")

    # Si altitude du site fournie, extraire la température au site
    if site_altitude:
        temp_at_site = np.interp(site_altitude, altitudes, temps_celsius)
        print(f"  Temp. à {site_altitude:.0f}m : {temp_at_site:.1f} °C")

    # Créer le graphique
    print("\nCréation du graphique...")
    fig, ax = plt.subplots(figsize=(10, 12))

    # Tracer le profil
    ax.plot(temps_celsius, altitudes / 1000,
            linewidth=2.5, color='#2E86AB', label='Profil WRF')

    # Marquer l'altitude du site si fournie
    if site_altitude:
        temp_at_site = np.interp(site_altitude, altitudes, temps_celsius)
        ax.axhline(y=site_altitude / 1000, color='red', linestyle='--',
                   linewidth=1.5, alpha=0.7, label=f'Altitude {site_name}')
        ax.plot(temp_at_site, site_altitude / 1000, 'ro',
                markersize=10, label=f'T = {temp_at_site:.1f}°C à {site_altitude:.0f}m')

    # Ajouter une ligne à 0°C
    ax.axvline(x=0, color='gray', linestyle=':', linewidth=1, alpha=0.5)

    # Labels et titre
    ax.set_xlabel('Température (°C)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Altitude (km)', fontsize=14, fontweight='bold')

    title = f'Profil Vertical de Température\n{site_name}'
    if site_altitude:
        title += f' ({site_altitude:.0f} m)'
    title += f'\n{datetime_obj.strftime("%d %B %Y à %H:%M UTC")}'
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)

    # Grille
    ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
    ax.grid(True, which='minor', alpha=0.15, linestyle='-', linewidth=0.3)
    ax.minorticks_on()

    # Légende
    ax.legend(loc='best', fontsize=11, framealpha=0.9)

    # Limites des axes
    ax.set_ylim(0, max_altitude / 1000)

    # Améliorer l'apparence
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Ajuster la mise en page
    plt.tight_layout()

    # Sauvegarder si demandé
    if output_file:
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Graphique sauvegardé : {output_file}")

    # Afficher si demandé
    if show_plot:
        plt.show()
    else:
        plt.close()

    print(f"\n{'='*70}")
    print("TERMINÉ")
    print(f"{'='*70}\n")

    return altitudes, temps_celsius


def plot_brunissard_2025_12_21():
    """
    Fonction spécifique pour tracer le profil de température à Brunissard
    le 21 décembre 2025 à minuit UTC.

    Brunissard est un village des Hautes-Alpes, France, situé à environ 1700m d'altitude.
    Coordonnées : 44.85°N, 6.62°E
    """
    # Coordonnées de Brunissard (Hautes-Alpes, France)
    BRUNISSARD_LAT = 44.8517
    BRUNISSARD_LON = 6.6175
    BRUNISSARD_ALT = 1700  # mètres

    # Date et heure : 21 décembre 2025 à minuit UTC
    target_datetime = datetime(2025, 12, 21, 0, 0, 0)

    # Fichier WRF (à adapter selon votre configuration)
    wrf_file = "wrfout_d01_2025-12-21_00:00:00"

    print("\n" + "🌡️ " * 35)
    print("PROFIL DE TEMPÉRATURE - BRUNISSARD")
    print("🌡️ " * 35)
    print("\n📍 Localisation : Brunissard (Hautes-Alpes, France)")
    print(f"   Coordonnées  : {BRUNISSARD_LAT:.4f}°N, {BRUNISSARD_LON:.4f}°E")
    print(f"   Altitude     : {BRUNISSARD_ALT} m")
    print(f"\n📅 Date/Heure   : {target_datetime.strftime('%d %B %Y à %H:%M UTC')}")
    print(f"   (Solstice d'hiver)")

    try:
        # Tracer le profil
        altitudes, temperatures = plot_temperature_profile(
            wrf_file=wrf_file,
            latitude=BRUNISSARD_LAT,
            longitude=BRUNISSARD_LON,
            datetime_obj=target_datetime,
            max_altitude=20000,  # Jusqu'à 20 km
            site_name="Brunissard",
            site_altitude=BRUNISSARD_ALT,
            output_file="brunissard_temperature_profile_2025-12-21.png",
            show_plot=True
        )

        # Statistiques supplémentaires
        print("\n📊 STATISTIQUES DU PROFIL")
        print(f"{'='*70}")

        # Température minimale
        min_temp_idx = np.argmin(temperatures)
        print(f"Température minimale : {temperatures[min_temp_idx]:.1f} °C à {altitudes[min_temp_idx]:.0f} m")

        # Température maximale
        max_temp_idx = np.argmax(temperatures)
        print(f"Température maximale : {temperatures[max_temp_idx]:.1f} °C à {altitudes[max_temp_idx]:.0f} m")

        # Gradient thermique moyen (°C/km)
        gradient = (temperatures[-1] - temperatures[0]) / (altitudes[-1] - altitudes[0]) * 1000
        print(f"Gradient thermique   : {gradient:.2f} °C/km")

        # Altitude du niveau 0°C (si existe)
        if temperatures.min() < 0 and temperatures.max() > 0:
            zero_altitude = np.interp(0, temperatures, altitudes)
            print(f"Altitude 0°C         : {zero_altitude:.0f} m")

        print(f"{'='*70}\n")

        # Afficher un échantillon du profil
        print("\n📋 ÉCHANTILLON DU PROFIL (tous les 2 km)")
        print(f"{'Altitude (m)':>15} | {'Température (°C)':>17}")
        print("-" * 36)

        for alt_km in range(0, int(max(altitudes) / 1000) + 1, 2):
            alt_m = alt_km * 1000
            if alt_m <= altitudes[-1]:
                temp = np.interp(alt_m, altitudes, temperatures)
                print(f"{alt_m:15.0f} | {temp:17.1f}")

    except FileNotFoundError as e:
        print(f"\n⚠️  ERREUR : {e}")
        print("\n💡 Pour utiliser cette fonction :")
        print("   1. Assurez-vous d'avoir un fichier WRF pour le 21 décembre 2025")
        print(f"   2. Le fichier doit être nommé : {wrf_file}")
        print("   3. Ou modifiez la variable 'wrf_file' dans la fonction")
        print("\n   Exemple de fichier WRF attendu :")
        print("   - wrfout_d01_2025-12-21_00:00:00")
        print("   - wrfout_d02_2025-12-21_00:00:00")

    except ImportError as e:
        print(f"\n⚠️  ERREUR : Bibliothèque manquante")
        print(f"   {e}")
        print("\n💡 Installez les dépendances WRF :")
        print("   pip install -r requirements-wrf.txt")
        print("   ou")
        print("   pip install wrf-python netCDF4 matplotlib numpy")


def print_usage_info():
    """Affiche les informations d'utilisation."""
    print("\n" + "="*70)
    print("UTILISATION DU MODULE")
    print("="*70)
    print("\nDeux façons d'utiliser ce module :")
    print("\n1. Fonction générique (n'importe quel site/date) :")
    print("-" * 70)
    print("""
from datetime import datetime
from plot_temperature_altitude import plot_temperature_profile

altitudes, temperatures = plot_temperature_profile(
    wrf_file='wrfout_d01_2025-12-21_00:00:00',
    latitude=44.85,
    longitude=6.62,
    datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
    site_name='Mon Site',
    site_altitude=1500,
    output_file='profil_temperature.png'
)
    """)

    print("\n2. Fonction spécifique Brunissard :")
    print("-" * 70)
    print("""
from plot_temperature_altitude import plot_brunissard_2025_12_21

plot_brunissard_2025_12_21()
    """)

    print("\n" + "="*70)
    print("PRÉREQUIS")
    print("="*70)
    print("\n- Fichier WRF valide pour la date demandée")
    print("- Bibliothèques installées : pip install -r requirements-wrf.txt")
    print("- matplotlib pour les graphiques")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    # Afficher les informations d'utilisation
    print_usage_info()

    # Exécuter la fonction pour Brunissard
    print("\n🚀 Exécution de l'exemple Brunissard...\n")
    plot_brunissard_2025_12_21()
