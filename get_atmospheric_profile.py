"""
Script pour récupérer et tracer les profils atmosphériques depuis Open-Meteo.
Récupère automatiquement les données météo en ligne (pas besoin de fichier WRF).

Calcule :
- Température T(z)
- Température potentielle θ(z)
- Composantes du vent u(z) et v(z)
- Vitesse du vent total V(z)
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict
import argparse
import sys


def get_location_coordinates(location_name: str) -> Tuple[float, float, float]:
    """Récupère les coordonnées par nom de lieu."""
    try:
        from geopy.geocoders import Nominatim
        from geopy.exc import GeocoderTimedOut, GeocoderServiceError
    except ImportError:
        print("\n⚠️  ERREUR : La bibliothèque geopy n'est pas installée")
        print("Installez avec: pip install geopy")
        sys.exit(1)

    try:
        geolocator = Nominatim(user_agent="openmeteo_profile")
        print(f"\n🔍 Recherche de '{location_name}'...")
        location = geolocator.geocode(location_name, timeout=10)

        if location is None:
            print(f"\n⚠️  ERREUR : Lieu '{location_name}' non trouvé")
            sys.exit(1)

        latitude = location.latitude
        longitude = location.longitude
        altitude = 0.0

        print(f"✓ Lieu trouvé : {location.address}")
        print(f"  Latitude  : {latitude:.4f}°")
        print(f"  Longitude : {longitude:.4f}°")

        return latitude, longitude, altitude

    except (GeocoderTimedOut, GeocoderServiceError) as e:
        print(f"\n⚠️  ERREUR : Problème de géolocalisation - {e}")
        sys.exit(1)


def pressure_to_altitude(pressure_hpa: float) -> float:
    """
    Convertit une pression en altitude approximative (formule barométrique).

    Args:
        pressure_hpa: Pression en hPa

    Returns:
        Altitude en mètres
    """
    # Formule barométrique internationale
    # h = 44330 * (1 - (P/P0)^(1/5.255))
    P0 = 1013.25  # Pression au niveau de la mer (hPa)
    altitude = 44330 * (1 - (pressure_hpa / P0) ** (1 / 5.255))
    return altitude


def calculate_potential_temperature(temperature_k: np.ndarray, pressure_hpa: np.ndarray) -> np.ndarray:
    """
    Calcule la température potentielle θ.

    θ = T * (P0/P)^(R/cp)
    où P0 = 1000 hPa, R/cp = 0.286

    Args:
        temperature_k: Température en Kelvin
        pressure_hpa: Pression en hPa

    Returns:
        Température potentielle θ en Kelvin
    """
    P0 = 1000.0  # hPa
    R_cp = 0.286  # Constante pour l'air sec

    theta = temperature_k * (P0 / pressure_hpa) ** R_cp
    return theta


def calculate_wind_components(windspeed: np.ndarray, winddirection: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Calcule les composantes u et v du vent.

    Convention météorologique :
    - Direction : d'où vient le vent (0° = Nord, 90° = Est, 180° = Sud, 270° = Ouest)
    - u : composante zonale (positive vers l'Est)
    - v : composante méridienne (positive vers le Nord)

    u = -V * sin(θ)
    v = -V * cos(θ)

    Args:
        windspeed: Vitesse du vent (m/s)
        winddirection: Direction du vent (degrés, 0-360)

    Returns:
        Tuple (u, v) composantes du vent en m/s
    """
    # Convertir direction en radians
    direction_rad = np.deg2rad(winddirection)

    # Calculer composantes (négatif car direction indique d'où vient le vent)
    u = -windspeed * np.sin(direction_rad)
    v = -windspeed * np.cos(direction_rad)

    return u, v


def fetch_atmospheric_profile(
    latitude: float,
    longitude: float,
    datetime_obj: datetime,
    use_archive: bool = False
) -> Dict:
    """
    Récupère les profils atmosphériques depuis Open-Meteo.

    Args:
        latitude: Latitude en degrés
        longitude: Longitude en degrés
        datetime_obj: Date et heure UTC
        use_archive: True pour données passées (>5 jours), False pour récentes

    Returns:
        Dictionnaire contenant les profils atmosphériques
    """
    try:
        import requests
    except ImportError:
        print("\n⚠️  ERREUR : requests n'est pas installé")
        print("Installez avec: pip install requests")
        sys.exit(1)

    print(f"\n{'='*70}")
    print("RÉCUPÉRATION DES DONNÉES OPEN-METEO")
    print(f"{'='*70}")
    print(f"Position  : {latitude:.4f}°N, {longitude:.4f}°E")
    print(f"Date/Heure: {datetime_obj.strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*70}\n")

    # Niveaux de pression disponibles dans Open-Meteo
    pressure_levels = [1000, 975, 950, 925, 900, 850, 800, 700, 600, 500, 400, 300, 250, 200, 150, 100, 70, 50, 30]

    # Variables à récupérer
    variables = [
        "temperature",
        "geopotential_height",
        "windspeed",
        "winddirection"
    ]

    # Construire les paramètres pour chaque niveau de pression
    pressure_params = []
    for var in variables:
        for level in pressure_levels:
            pressure_params.append(f"{var}_{level}hPa")

    # Choisir l'API selon la date
    days_diff = (datetime.now() - datetime_obj).days

    if days_diff > 5 or use_archive:
        # Données historiques (Archive API)
        url = "https://archive-api.open-meteo.com/v1/archive"
        print("📡 Utilisation de l'API Archive (données historiques)")

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": datetime_obj.strftime("%Y-%m-%d"),
            "end_date": datetime_obj.strftime("%Y-%m-%d"),
            "hourly": ",".join(pressure_params),
            "timezone": "UTC"
        }
    else:
        # Données récentes (Forecast API)
        url = "https://api.open-meteo.com/v1/forecast"
        print("📡 Utilisation de l'API Forecast (données récentes)")

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": ",".join(pressure_params),
            "past_days": min(days_diff + 1, 92),  # Max 92 jours
            "forecast_days": 1,
            "timezone": "UTC"
        }

    print(f"🌐 Téléchargement depuis Open-Meteo...")
    print(f"   URL: {url}")

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        if "hourly" not in data:
            print("\n⚠️  ERREUR : Aucune donnée horaire reçue")
            print(f"Réponse: {data}")
            sys.exit(1)

        hourly_data = data["hourly"]

        # Trouver l'index temporel le plus proche
        times = [datetime.fromisoformat(t.replace('Z', '+00:00')) for t in hourly_data["time"]]
        time_diffs = [abs((t - datetime_obj).total_seconds()) for t in times]
        time_idx = int(np.argmin(time_diffs))

        closest_time = times[time_idx]
        print(f"✓ Données récupérées pour {closest_time.strftime('%Y-%m-%d %H:%M UTC')}")

        # Extraire les profils pour ce moment
        profiles = {
            "pressure": [],
            "altitude": [],
            "temperature": [],
            "windspeed": [],
            "winddirection": [],
            "geopotential_height": []
        }

        for level in pressure_levels:
            # Température
            temp_key = f"temperature_{level}hPa"
            if temp_key in hourly_data and hourly_data[temp_key][time_idx] is not None:
                temp_c = hourly_data[temp_key][time_idx]
                temp_k = temp_c + 273.15

                # Vent
                ws_key = f"windspeed_{level}hPa"
                wd_key = f"winddirection_{level}hPa"
                windspeed = hourly_data.get(ws_key, [None] * len(times))[time_idx]
                winddirection = hourly_data.get(wd_key, [None] * len(times))[time_idx]

                # Géopotentiel
                gh_key = f"geopotential_height_{level}hPa"
                geopotential_height = hourly_data.get(gh_key, [None] * len(times))[time_idx]

                # Utiliser géopotentiel si disponible, sinon formule barométrique
                if geopotential_height is not None:
                    altitude = geopotential_height
                else:
                    altitude = pressure_to_altitude(level)

                profiles["pressure"].append(level)
                profiles["altitude"].append(altitude)
                profiles["temperature"].append(temp_k)
                profiles["windspeed"].append(windspeed if windspeed is not None else 0)
                profiles["winddirection"].append(winddirection if winddirection is not None else 0)
                profiles["geopotential_height"].append(geopotential_height)

        # Convertir en arrays numpy
        for key in profiles:
            profiles[key] = np.array(profiles[key])

        print(f"✓ {len(profiles['pressure'])} niveaux de pression récupérés")
        print(f"  Altitude min: {profiles['altitude'].min():.0f} m")
        print(f"  Altitude max: {profiles['altitude'].max():.0f} m")

        return profiles

    except requests.exceptions.RequestException as e:
        print(f"\n❌ ERREUR lors de la récupération : {e}")
        sys.exit(1)


def plot_atmospheric_profiles(
    profiles: Dict,
    site_name: str,
    site_altitude: Optional[float] = None,
    datetime_obj: Optional[datetime] = None,
    output_file: Optional[str] = None,
    show_plot: bool = True
) -> None:
    """
    Trace les profils atmosphériques.

    Args:
        profiles: Dictionnaire contenant les profils
        site_name: Nom du site
        site_altitude: Altitude du site (optionnel)
        datetime_obj: Date et heure
        output_file: Fichier de sortie PNG
        show_plot: Afficher le graphique
    """
    # Extraire les données
    altitudes = profiles["altitude"]
    temperatures_k = profiles["temperature"]
    pressures = profiles["pressure"]
    windspeed = profiles["windspeed"]
    winddirection = profiles["winddirection"]

    # Calculer température potentielle θ
    theta = calculate_potential_temperature(temperatures_k, pressures)

    # Calculer composantes du vent u et v
    u, v = calculate_wind_components(windspeed, winddirection)

    # Températures en Celsius
    temps_celsius = temperatures_k - 273.15
    theta_celsius = theta - 273.15

    print(f"\n{'='*70}")
    print("CALCULS EFFECTUÉS")
    print(f"{'='*70}")
    print(f"✓ Température T(z)")
    print(f"✓ Température potentielle θ(z)")
    print(f"✓ Composantes du vent u(z), v(z)")
    print(f"✓ Vitesse du vent V(z)")
    print(f"{'='*70}\n")

    # Créer une figure avec 4 sous-graphiques
    fig, axes = plt.subplots(1, 4, figsize=(20, 10))

    # Convertir altitudes en km
    alt_km = altitudes / 1000

    # 1. Température T et θ
    ax1 = axes[0]
    ax1.plot(temps_celsius, alt_km, 'b-', linewidth=2, label='T (température)')
    ax1.plot(theta_celsius, alt_km, 'r--', linewidth=2, label='θ (potentielle)')
    ax1.axvline(x=0, color='gray', linestyle=':', linewidth=1, alpha=0.5)
    if site_altitude:
        ax1.axhline(y=site_altitude/1000, color='green', linestyle='--', linewidth=1.5, alpha=0.7)
    ax1.set_xlabel('Température (°C)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Altitude (km)', fontsize=12, fontweight='bold')
    ax1.set_title('Profil de Température', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=10)

    # 2. Composante u du vent
    ax2 = axes[1]
    ax2.plot(u, alt_km, 'b-', linewidth=2, label='u (zonale, Est+)')
    ax2.axvline(x=0, color='gray', linestyle=':', linewidth=1, alpha=0.5)
    if site_altitude:
        ax2.axhline(y=site_altitude/1000, color='green', linestyle='--', linewidth=1.5, alpha=0.7)
    ax2.set_xlabel('u (m/s)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Altitude (km)', fontsize=12, fontweight='bold')
    ax2.set_title('Composante Zonale du Vent', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=10)

    # 3. Composante v du vent
    ax3 = axes[2]
    ax3.plot(v, alt_km, 'r-', linewidth=2, label='v (méridienne, Nord+)')
    ax3.axvline(x=0, color='gray', linestyle=':', linewidth=1, alpha=0.5)
    if site_altitude:
        ax3.axhline(y=site_altitude/1000, color='green', linestyle='--', linewidth=1.5, alpha=0.7)
    ax3.set_xlabel('v (m/s)', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Altitude (km)', fontsize=12, fontweight='bold')
    ax3.set_title('Composante Méridienne du Vent', fontsize=14, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.legend(fontsize=10)

    # 4. Vitesse totale du vent
    ax4 = axes[3]
    ax4.plot(windspeed, alt_km, 'g-', linewidth=2, label='V = √(u² + v²)')
    if site_altitude:
        ax4.axhline(y=site_altitude/1000, color='green', linestyle='--', linewidth=1.5, alpha=0.7)
    ax4.set_xlabel('Vitesse (m/s)', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Altitude (km)', fontsize=12, fontweight='bold')
    ax4.set_title('Vitesse du Vent', fontsize=14, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.legend(fontsize=10)

    # Titre général
    title = f'Profils Atmosphériques - {site_name}'
    if datetime_obj:
        title += f'\n{datetime_obj.strftime("%d %B %Y à %H:%M UTC")}'
    fig.suptitle(title, fontsize=16, fontweight='bold')

    plt.tight_layout()

    if output_file:
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"✓ Graphique sauvegardé : {output_file}")

    if show_plot:
        plt.show()
    else:
        plt.close()


def print_statistics(profiles: Dict) -> None:
    """Affiche les statistiques des profils."""
    altitudes = profiles["altitude"]
    temps_k = profiles["temperature"]
    temps_c = temps_k - 273.15
    pressures = profiles["pressure"]
    windspeed = profiles["windspeed"]
    u, v = calculate_wind_components(windspeed, profiles["winddirection"])
    theta = calculate_potential_temperature(temps_k, pressures)

    print(f"\n{'='*70}")
    print("STATISTIQUES DES PROFILS")
    print(f"{'='*70}")

    print(f"\n📊 TEMPÉRATURE")
    print(f"  Min : {temps_c.min():.1f} °C à {altitudes[temps_c.argmin()]:.0f} m")
    print(f"  Max : {temps_c.max():.1f} °C à {altitudes[temps_c.argmax()]:.0f} m")

    # Gradient thermique
    if len(altitudes) > 1:
        dT = temps_c[-1] - temps_c[0]
        dz = altitudes[-1] - altitudes[0]
        gradient = (dT / dz) * 1000  # °C/km
        print(f"  Gradient moyen : {gradient:.2f} °C/km")

    print(f"\n💨 VENT")
    print(f"  Vitesse max : {windspeed.max():.1f} m/s à {altitudes[windspeed.argmax()]:.0f} m")
    print(f"  u max : {u.max():.1f} m/s (vers l'Est)")
    print(f"  u min : {u.min():.1f} m/s (vers l'Ouest)")
    print(f"  v max : {v.max():.1f} m/s (vers le Nord)")
    print(f"  v min : {v.min():.1f} m/s (vers le Sud)")

    print(f"\n🌡️  TEMPÉRATURE POTENTIELLE θ")
    theta_c = theta - 273.15
    print(f"  Min : {theta_c.min():.1f} °C")
    print(f"  Max : {theta_c.max():.1f} °C")

    # Stabilité atmosphérique (dθ/dz)
    if len(altitudes) > 1:
        dtheta = theta[-1] - theta[0]
        dz = altitudes[-1] - altitudes[0]
        stability = (dtheta / dz) * 1000  # K/km
        print(f"  Gradient dθ/dz : {stability:.2f} K/km", end="")
        if stability > 0:
            print(" (atmosphère stable)")
        else:
            print(" (atmosphère instable)")

    print(f"\n{'='*70}\n")


def parse_arguments():
    """Parse les arguments de ligne de commande."""
    parser = argparse.ArgumentParser(
        description='Récupère et trace les profils atmosphériques depuis Open-Meteo.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:

  1. Avec coordonnées:
     python %(prog)s --lat 44.8517 --lon 6.6175 --alt 1700 \\
                     --date 2025-12-21 --time 00:00

  2. Avec nom de lieu:
     python %(prog)s --location "Brunissard, France" --alt 1700 \\
                     --date 2025-12-21 --time 00:00

  3. Données historiques (>5 jours):
     python %(prog)s --location "Paris, France" \\
                     --date 2024-01-01 --time 12:00 --archive

Note: Les données sont téléchargées automatiquement depuis Open-Meteo.
      Aucun fichier local n'est nécessaire !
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

    parser.add_argument('--archive', action='store_true',
                       help='Forcer utilisation API Archive (données >5 jours)')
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
            print(f"  Altitude : {altitude:.0f} m (fournie par l'utilisateur)")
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
    except (ValueError, IndexError):
        print(f"\n⚠️  ERREUR : Format date/heure invalide")
        print(f"  Date : AAAA-MM-JJ, Heure : HH:MM")
        sys.exit(1)

    # Résumé
    print("\n" + "="*70)
    print("PARAMÈTRES")
    print("="*70)
    print(f"Lieu      : {site_name}")
    print(f"Position  : {latitude:.4f}°N, {longitude:.4f}°E")
    if altitude > 0:
        print(f"Altitude  : {altitude:.0f} m")
    print(f"Date/Heure: {datetime_obj.strftime('%d/%m/%Y %H:%M UTC')}")
    print("="*70)

    # Récupérer les données
    try:
        profiles = fetch_atmospheric_profile(
            latitude=latitude,
            longitude=longitude,
            datetime_obj=datetime_obj,
            use_archive=args.archive
        )

        # Afficher statistiques
        print_statistics(profiles)

        # Tracer les profils
        plot_atmospheric_profiles(
            profiles=profiles,
            site_name=site_name,
            site_altitude=altitude if altitude > 0 else None,
            datetime_obj=datetime_obj,
            output_file=args.output,
            show_plot=not args.no_show
        )

        print("✅ Terminé !")

    except Exception as e:
        print(f"\n❌ ERREUR : {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
