"""
Script AUTONOME pour tracer le profil vertical de température depuis WRF.
Ne nécessite PAS le module astro_seeing.
Utilise uniquement netCDF4 et numpy (pas de wrf-python).
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple
import argparse
import sys


class SimpleWRFReader:
    """Lecteur WRF simple utilisant uniquement netCDF4 (sans wrf-python)."""

    def __init__(self, wrf_file_path: str):
        """
        Initialise le lecteur WRF.

        Args:
            wrf_file_path: Chemin vers le fichier WRF NetCDF
        """
        try:
            import netCDF4
        except ImportError:
            print("\n⚠️  ERREUR : netCDF4 n'est pas installé")
            print("Installez avec: pip install netCDF4")
            sys.exit(1)

        self.wrf_file_path = Path(wrf_file_path)

        if not self.wrf_file_path.exists():
            raise FileNotFoundError(f"Fichier WRF non trouvé: {wrf_file_path}")

        self.ncfile = netCDF4.Dataset(str(self.wrf_file_path))

    def get_temperature_profile(
        self,
        latitude: float,
        longitude: float,
        datetime_obj: datetime,
        max_altitude: float = 20000
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extrait un profil vertical de température.

        Args:
            latitude: Latitude en degrés décimaux
            longitude: Longitude en degrés décimaux
            datetime_obj: Date et heure
            max_altitude: Altitude maximale en mètres

        Returns:
            Tuple (altitudes, temperatures) en (mètres, Kelvin)
        """
        # Trouver l'index temporel
        time_index = self._find_time_index(datetime_obj)

        # Extraire les données WRF
        T = self.ncfile.variables['T'][time_index, :]  # Température potentielle perturbée
        P = self.ncfile.variables['P'][time_index, :]  # Pression perturbée
        PB = self.ncfile.variables['PB'][time_index, :]  # Pression de base
        PH = self.ncfile.variables['PH'][time_index, :]  # Géopotentiel perturbé
        PHB = self.ncfile.variables['PHB'][time_index, :]  # Géopotentiel de base

        XLAT = self.ncfile.variables['XLAT'][time_index, :]
        XLONG = self.ncfile.variables['XLONG'][time_index, :]

        # Température potentielle complète
        T00 = 300.0  # Température de référence (K)
        theta = T + T00

        # Pression totale
        pressure = P + PB  # Pa

        # Géopotentiel et hauteur
        geopotential = PH + PHB
        height = geopotential / 9.81  # m

        # Dé-stagger la hauteur (moyenne entre niveaux)
        height_destagger = (height[:-1, :, :] + height[1:, :, :]) / 2.0

        # Trouver le point de grille le plus proche
        distances = np.sqrt((XLAT - latitude)**2 + (XLONG - longitude)**2)
        min_idx = np.unravel_index(distances.argmin(), distances.shape)
        y_idx, x_idx = min_idx

        # Extraire les profils verticaux
        theta_profile = theta[:, y_idx, x_idx]
        pressure_profile = pressure[:, y_idx, x_idx]
        height_profile = height_destagger[:, y_idx, x_idx]

        # Convertir température potentielle en température (Kelvin)
        # T = theta * (P/P0)^(R/cp)
        P0 = 100000.0  # Pa
        R_cp = 0.2854
        temp_profile = theta_profile * (pressure_profile / P0)**R_cp

        # Filtrer par altitude maximale
        mask = height_profile <= max_altitude
        height_profile = height_profile[mask]
        temp_profile = temp_profile[mask]

        return height_profile, temp_profile

    def _find_time_index(self, datetime_obj: datetime) -> int:
        """Trouve l'index temporel le plus proche."""
        times = self.ncfile.variables['Times'][:]

        # Convertir les bytes en string
        time_strings = []
        for time in times:
            if isinstance(time, np.ndarray):
                time_str = ''.join(t.decode('utf-8') if isinstance(t, bytes) else t for t in time)
            else:
                time_str = time.decode('utf-8') if isinstance(time, bytes) else time
            time_strings.append(time_str)

        # Convertir en datetime
        wrf_times = [
            datetime.strptime(ts.replace('_', ' '), '%Y-%m-%d %H:%M:%S')
            for ts in time_strings
        ]

        # Trouver le temps le plus proche
        time_diffs = [abs((t - datetime_obj).total_seconds()) for t in wrf_times]
        return int(np.argmin(time_diffs))

    def close(self):
        """Ferme le fichier."""
        self.ncfile.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def get_location_coordinates(location_name: str) -> Tuple[float, float, float]:
    """Récupère les coordonnées par nom de lieu."""
    try:
        from geopy.geocoders import Nominatim
        from geopy.exc import GeocoderTimedOut, GeocoderServiceError
    except ImportError:
        print("\n⚠️  ERREUR : La bibliothèque geopy n'est pas installée")
        print("Pour utiliser la géolocalisation par nom de lieu :")
        print("  pip install geopy")
        sys.exit(1)

    try:
        geolocator = Nominatim(user_agent="wrf_temperature_profile")
        print(f"\n🔍 Recherche de '{location_name}'...")
        location = geolocator.geocode(location_name, timeout=10)

        if location is None:
            print(f"\n⚠️  ERREUR : Lieu '{location_name}' non trouvé")
            print("Utilisez les coordonnées directement avec --lat --lon --alt")
            sys.exit(1)

        latitude = location.latitude
        longitude = location.longitude
        altitude = 0.0

        print(f"✓ Lieu trouvé : {location.address}")
        print(f"  Latitude  : {latitude:.4f}°")
        print(f"  Longitude : {longitude:.4f}°")
        print(f"  Altitude  : {altitude:.0f} m (à spécifier avec --alt)")

        return latitude, longitude, altitude

    except (GeocoderTimedOut, GeocoderServiceError) as e:
        print(f"\n⚠️  ERREUR : Problème de géolocalisation - {e}")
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
    """Trace le profil vertical de température."""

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

    # Extraire le profil avec le lecteur simple
    print("Extraction des données WRF...")
    with SimpleWRFReader(wrf_file) as wrf:
        altitudes, temperatures = wrf.get_temperature_profile(
            latitude=latitude,
            longitude=longitude,
            datetime_obj=datetime_obj,
            max_altitude=max_altitude
        )

    # Convertir en Celsius
    temps_celsius = temperatures - 273.15

    print(f"✓ Profil extrait : {len(altitudes)} niveaux verticaux")
    print(f"  Altitude min   : {altitudes[0]:.0f} m")
    print(f"  Altitude max   : {altitudes[-1]:.0f} m")
    print(f"  Temp. au sol   : {temps_celsius[0]:.1f} °C")
    print(f"  Temp. en alt.  : {temps_celsius[-1]:.1f} °C")

    if site_altitude:
        temp_at_site = np.interp(site_altitude, altitudes, temps_celsius)
        print(f"  Temp. à {site_altitude:.0f}m : {temp_at_site:.1f} °C")

    # Créer le graphique
    print("\nCréation du graphique...")
    fig, ax = plt.subplots(figsize=(10, 12))

    ax.plot(temps_celsius, altitudes / 1000,
            linewidth=2.5, color='#2E86AB', label='Profil WRF')

    if site_altitude:
        temp_at_site = np.interp(site_altitude, altitudes, temps_celsius)
        ax.axhline(y=site_altitude / 1000, color='red', linestyle='--',
                   linewidth=1.5, alpha=0.7, label=f'Altitude {site_name}')
        ax.plot(temp_at_site, site_altitude / 1000, 'ro',
                markersize=10, label=f'T = {temp_at_site:.1f}°C à {site_altitude:.0f}m')

    ax.axvline(x=0, color='gray', linestyle=':', linewidth=1, alpha=0.5)
    ax.set_xlabel('Température (°C)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Altitude (km)', fontsize=14, fontweight='bold')

    title = f'Profil Vertical de Température\n{site_name}'
    if site_altitude:
        title += f' ({site_altitude:.0f} m)'
    title += f'\n{datetime_obj.strftime("%d %B %Y à %H:%M UTC")}'
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)

    ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
    ax.grid(True, which='minor', alpha=0.15, linestyle='-', linewidth=0.3)
    ax.minorticks_on()
    ax.legend(loc='best', fontsize=11, framealpha=0.9)
    ax.set_ylim(0, max_altitude / 1000)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()

    if output_file:
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Graphique sauvegardé : {output_file}")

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

  1. Avec coordonnées:
     python %(prog)s --lat 44.8517 --lon 6.6175 --alt 1700 \\
                     --date 2025-12-21 --time 00:00 \\
                     --wrf wrfout_d01_2025-12-21_00:00:00

  2. Avec nom de lieu:
     python %(prog)s --location "Brunissard, France" --alt 1700 \\
                     --date 2025-12-21 --time 00:00 \\
                     --wrf wrfout_d01_2025-12-21_00:00:00
        """
    )

    location_group = parser.add_argument_group('Localisation')
    location_mutex = location_group.add_mutually_exclusive_group(required=True)

    location_mutex.add_argument('--location', '--lieu', type=str,
                               help='Nom du lieu (ex: "Brunissard, France")')
    location_mutex.add_argument('--lat', '--latitude', type=float,
                               help='Latitude en degrés décimaux')

    parser.add_argument('--lon', '--longitude', type=float,
                       help='Longitude (requis avec --lat)')
    parser.add_argument('--alt', '--altitude', type=float, default=None,
                       help='Altitude du site en mètres')

    datetime_group = parser.add_argument_group('Date et heure')
    datetime_group.add_argument('--date', type=str, required=True,
                               help='Date AAAA-MM-JJ (ex: 2025-12-21)')
    datetime_group.add_argument('--time', '--heure', type=str, required=True,
                               help='Heure UTC HH:MM (ex: 00:00)')

    parser.add_argument('--wrf', type=str, required=True,
                       help='Fichier WRF NetCDF')
    parser.add_argument('--max-alt', type=float, default=20000,
                       help='Altitude maximale (défaut: 20000m)')
    parser.add_argument('--name', type=str, default=None,
                       help='Nom du site pour le titre')
    parser.add_argument('--output', '-o', type=str, default=None,
                       help='Fichier PNG de sortie')
    parser.add_argument('--no-show', action='store_true',
                       help='Ne pas afficher le graphique')

    return parser.parse_args()


def main():
    """Fonction principale."""
    args = parse_arguments()

    # Validation
    if args.lat is not None and args.lon is None:
        print("\n⚠️  ERREUR : --lon requis avec --lat")
        sys.exit(1)

    # Localisation
    if args.location:
        latitude, longitude, altitude = get_location_coordinates(args.location)
        site_name = args.name if args.name else args.location
        if args.alt is not None:
            altitude = args.alt
    else:
        latitude = args.lat
        longitude = args.lon
        altitude = args.alt if args.alt is not None else 0.0
        site_name = args.name if args.name else f"{latitude:.4f}°N, {longitude:.4f}°E"

    # Parser date/heure
    try:
        year, month, day = map(int, args.date.split('-'))
        hour, minute = map(int, args.time.split(':'))
        datetime_obj = datetime(year, month, day, hour, minute, 0)
    except (ValueError, IndexError) as e:
        print(f"\n⚠️  ERREUR : Format date/heure invalide")
        print(f"  Date : AAAA-MM-JJ, Heure : HH:MM")
        sys.exit(1)

    # Résumé
    print("\n" + "="*70)
    print("PARAMÈTRES")
    print("="*70)
    print(f"Lieu      : {site_name}")
    print(f"Position  : {latitude:.4f}°N, {longitude:.4f}°E, {altitude:.0f}m")
    print(f"Date/Heure: {datetime_obj.strftime('%d/%m/%Y %H:%M UTC')}")
    print(f"Fichier   : {args.wrf}")
    print("="*70)

    # Tracer
    try:
        altitudes, temps = plot_temperature_profile(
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

        # Statistiques
        print("\n📊 STATISTIQUES")
        print(f"{'='*70}")
        print(f"Temp. min : {temps.min():.1f} °C à {altitudes[temps.argmin()]:.0f} m")
        print(f"Temp. max : {temps.max():.1f} °C à {altitudes[temps.argmax()]:.0f} m")
        gradient = (temps[-1] - temps[0]) / (altitudes[-1] - altitudes[0]) * 1000
        print(f"Gradient  : {gradient:.2f} °C/km")
        if temps.min() < 0 < temps.max():
            print(f"Altitude 0°C : {np.interp(0, temps, altitudes):.0f} m")
        print(f"{'='*70}\n")

        print("✅ Terminé !")

    except Exception as e:
        print(f"\n❌ ERREUR : {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
