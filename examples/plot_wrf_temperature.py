"""
Script pour tracer le profil vertical de température depuis un fichier WRF.
Accepte les paramètres en ligne de commande : lieu (coordonnées ou nom) et date/heure.
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
import argparse
import sys


def get_location_coordinates(location_name: str) -> Tuple[float, float, float]:
    """
    Récupère les coordonnées (lat, lon, altitude) d'un lieu par son nom.

    Args:
        location_name: Nom du lieu (ex: "Brunissard, France")

    Returns:
        Tuple (latitude, longitude, altitude)
    """
    try:
        from geopy.geocoders import Nominatim
        from geopy.exc import GeocoderTimedOut, GeocoderServiceError
    except ImportError:
        print("\n⚠️  ERREUR : La bibliothèque geopy n'est pas installée")
        print("Pour utiliser la géolocalisation par nom de lieu :")
        print("  pip install geopy")
        sys.exit(1)

    try:
        # Créer un géocodeur
        geolocator = Nominatim(user_agent="wrf_temperature_profile")

        # Rechercher le lieu
        print(f"\n🔍 Recherche de '{location_name}'...")
        location = geolocator.geocode(location_name, timeout=10)

        if location is None:
            print(f"\n⚠️  ERREUR : Lieu '{location_name}' non trouvé")
            print("Suggestions :")
            print("  - Vérifiez l'orthographe")
            print("  - Ajoutez le pays (ex: 'Brunissard, France')")
            print("  - Utilisez les coordonnées directement avec --lat --lon --alt")
            sys.exit(1)

        latitude = location.latitude
        longitude = location.longitude

        # L'altitude n'est généralement pas fournie par Nominatim
        # On utilise une valeur par défaut ou on pourrait utiliser une API d'altitude
        altitude = 0.0  # Altitude par défaut

        print(f"✓ Lieu trouvé : {location.address}")
        print(f"  Latitude  : {latitude:.4f}°")
        print(f"  Longitude : {longitude:.4f}°")
        print(f"  Altitude  : {altitude:.0f} m (valeur par défaut - à ajuster si nécessaire)")

        # Demander confirmation de l'altitude
        print("\n⚠️  L'altitude n'a pas pu être déterminée automatiquement.")
        print("  Utilisez l'option --alt pour spécifier l'altitude exacte.")

        return latitude, longitude, altitude

    except (GeocoderTimedOut, GeocoderServiceError) as e:
        print(f"\n⚠️  ERREUR : Problème de géolocalisation - {e}")
        print("Veuillez réessayer ou utiliser les coordonnées directement.")
        sys.exit(1)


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
    """
    try:
        from astro_seeing import WRFTemperatureProvider
    except ImportError:
        print("\n⚠️  ERREUR : Module astro_seeing non trouvé")
        print("Assurez-vous que le module est installé :")
        print("  cd /home/user/seeing")
        print("  pip install -e .")
        sys.exit(1)

    # Vérifier que le fichier existe
    if not Path(wrf_file).exists():
        print(f"\n⚠️  ERREUR : Fichier WRF non trouvé: {wrf_file}")
        print("\nVeuillez :")
        print("  1. Vérifier le chemin du fichier WRF")
        print("  2. Utiliser l'option --wrf pour spécifier le fichier")
        print(f"  3. S'assurer que le fichier existe pour la date demandée")
        sys.exit(1)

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


def parse_arguments():
    """Parse les arguments de ligne de commande."""
    parser = argparse.ArgumentParser(
        description='Trace le profil vertical de température depuis un fichier WRF.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:

  1. Avec coordonnées directes:
     python %(prog)s --lat 44.8517 --lon 6.6175 --alt 1700 \\
                     --date 2025-12-21 --time 00:00 \\
                     --wrf wrfout_d01_2025-12-21_00:00:00

  2. Avec nom de lieu:
     python %(prog)s --location "Brunissard, France" --alt 1700 \\
                     --date 2025-12-21 --time 00:00 \\
                     --wrf wrfout_d01_2025-12-21_00:00:00

  3. Avec nom de lieu (altitude sera 0 par défaut):
     python %(prog)s --location "Paris, France" \\
                     --date 2025-12-21 --time 12:00 \\
                     --wrf wrfout_d01_2025-12-21_12:00:00

Note: L'option --location nécessite la bibliothèque geopy:
      pip install geopy
        """
    )

    # Groupe pour la localisation
    location_group = parser.add_argument_group('Localisation (choisir l\'une des options)')
    location_mutex = location_group.add_mutually_exclusive_group(required=True)

    location_mutex.add_argument(
        '--location', '--lieu',
        type=str,
        help='Nom du lieu (ex: "Brunissard, France"). Nécessite geopy.'
    )

    location_mutex.add_argument(
        '--lat', '--latitude',
        type=float,
        help='Latitude en degrés décimaux (ex: 44.8517)'
    )

    parser.add_argument(
        '--lon', '--longitude',
        type=float,
        help='Longitude en degrés décimaux (ex: 6.6175). Requis si --lat est utilisé.'
    )

    parser.add_argument(
        '--alt', '--altitude',
        type=float,
        default=None,
        help='Altitude du site en mètres (ex: 1700). Optionnel.'
    )

    # Groupe pour la date et l'heure
    datetime_group = parser.add_argument_group('Date et heure')

    datetime_group.add_argument(
        '--date',
        type=str,
        required=True,
        help='Date au format AAAA-MM-JJ (ex: 2025-12-21)'
    )

    datetime_group.add_argument(
        '--time', '--heure',
        type=str,
        required=True,
        help='Heure UTC au format HH:MM (ex: 00:00 ou 14:30)'
    )

    # Fichier WRF
    parser.add_argument(
        '--wrf',
        type=str,
        required=True,
        help='Chemin vers le fichier WRF NetCDF (ex: wrfout_d01_2025-12-21_00:00:00)'
    )

    # Options supplémentaires
    parser.add_argument(
        '--max-alt', '--max-altitude',
        type=float,
        default=20000,
        help='Altitude maximale du profil en mètres (défaut: 20000)'
    )

    parser.add_argument(
        '--name', '--nom',
        type=str,
        default=None,
        help='Nom du site pour le titre du graphique (optionnel)'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        default=None,
        help='Nom du fichier de sortie PNG (ex: profil.png). Optionnel.'
    )

    parser.add_argument(
        '--no-show',
        action='store_true',
        help='Ne pas afficher le graphique (juste sauvegarder)'
    )

    return parser.parse_args()


def main():
    """Fonction principale."""
    # Parser les arguments
    args = parse_arguments()

    # Validation des arguments
    if args.lat is not None and args.lon is None:
        print("\n⚠️  ERREUR : --lon est requis quand --lat est spécifié")
        sys.exit(1)

    if args.lon is not None and args.lat is None:
        print("\n⚠️  ERREUR : --lat est requis quand --lon est spécifié")
        sys.exit(1)

    # Déterminer la localisation
    if args.location:
        # Utiliser la géolocalisation
        latitude, longitude, altitude = get_location_coordinates(args.location)
        site_name = args.name if args.name else args.location

        # Si altitude fournie en argument, l'utiliser
        if args.alt is not None:
            altitude = args.alt
            print(f"  Altitude ajustée : {altitude:.0f} m (fournie par l'utilisateur)")
    else:
        # Utiliser les coordonnées directes
        latitude = args.lat
        longitude = args.lon
        altitude = args.alt if args.alt is not None else 0.0
        site_name = args.name if args.name else f"{latitude:.4f}°N, {longitude:.4f}°E"

    # Parser la date et l'heure
    try:
        date_parts = args.date.split('-')
        if len(date_parts) != 3:
            raise ValueError("Format de date invalide")
        year = int(date_parts[0])
        month = int(date_parts[1])
        day = int(date_parts[2])

        time_parts = args.time.split(':')
        if len(time_parts) != 2:
            raise ValueError("Format d'heure invalide")
        hour = int(time_parts[0])
        minute = int(time_parts[1])

        datetime_obj = datetime(year, month, day, hour, minute, 0)

    except (ValueError, IndexError) as e:
        print(f"\n⚠️  ERREUR : Format de date/heure invalide")
        print(f"  Date attendue : AAAA-MM-JJ (ex: 2025-12-21)")
        print(f"  Heure attendue: HH:MM (ex: 00:00 ou 14:30)")
        print(f"  Détails: {e}")
        sys.exit(1)

    # Générer un nom de fichier de sortie par défaut si non spécifié
    if args.output is None and args.no_show:
        # Si --no-show est activé mais pas de fichier de sortie, en générer un
        safe_name = site_name.replace(' ', '_').replace(',', '').replace('/', '_')
        date_str = datetime_obj.strftime('%Y-%m-%d_%H%M')
        args.output = f"temperature_profile_{safe_name}_{date_str}.png"

    # Afficher un résumé
    print("\n" + "="*70)
    print("PARAMÈTRES DE L'EXTRACTION")
    print("="*70)
    print(f"Lieu           : {site_name}")
    print(f"Latitude       : {latitude:.4f}°N")
    print(f"Longitude      : {longitude:.4f}°E")
    print(f"Altitude       : {altitude:.0f} m")
    print(f"Date           : {datetime_obj.strftime('%d/%m/%Y')}")
    print(f"Heure UTC      : {datetime_obj.strftime('%H:%M')}")
    print(f"Fichier WRF    : {args.wrf}")
    print(f"Altitude max   : {args.max_alt:.0f} m")
    if args.output:
        print(f"Fichier sortie : {args.output}")
    print("="*70)

    # Tracer le profil
    try:
        altitudes, temperatures = plot_temperature_profile(
            wrf_file=args.wrf,
            latitude=latitude,
            longitude=longitude,
            datetime_obj=datetime_obj,
            max_altitude=args.max_alt,
            site_name=site_name,
            site_altitude=altitude if altitude > 0 else None,
            output_file=args.output,
            show_plot=not args.no_show
        )

        # Afficher des statistiques
        print("\n📊 STATISTIQUES DU PROFIL")
        print(f"{'='*70}")

        min_temp_idx = np.argmin(temperatures)
        print(f"Température minimale : {temperatures[min_temp_idx]:.1f} °C à {altitudes[min_temp_idx]:.0f} m")

        max_temp_idx = np.argmax(temperatures)
        print(f"Température maximale : {temperatures[max_temp_idx]:.1f} °C à {altitudes[max_temp_idx]:.0f} m")

        gradient = (temperatures[-1] - temperatures[0]) / (altitudes[-1] - altitudes[0]) * 1000
        print(f"Gradient thermique   : {gradient:.2f} °C/km")

        if temperatures.min() < 0 and temperatures.max() > 0:
            zero_altitude = np.interp(0, temperatures, altitudes)
            print(f"Altitude 0°C         : {zero_altitude:.0f} m")

        print(f"{'='*70}\n")

        print("✅ Extraction terminée avec succès !")

    except Exception as e:
        print(f"\n❌ ERREUR lors de l'extraction : {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
