"""
Exemple d'utilisation de WRFTemperatureProvider
pour extraire la température depuis des fichiers WRF.
"""

from datetime import datetime
from astro_seeing.wrf_temperature import WRFTemperatureProvider, get_wrf_temperature


def exemple_basic():
    """Exemple d'utilisation basique."""
    print("=" * 60)
    print("EXEMPLE 1: Utilisation basique avec wrf-python")
    print("=" * 60)

    # Chemin vers votre fichier WRF (à adapter)
    wrf_file = "wrfout_d01_2024-01-01_00:00:00"

    # Coordonnées du Pic du Midi
    latitude = 42.9369
    longitude = 0.1411
    altitude = 2877.0  # mètres

    # Date et heure d'intérêt
    target_datetime = datetime(2024, 1, 1, 12, 0, 0)

    try:
        # Créer le provider
        provider = WRFTemperatureProvider(wrf_file, backend='wrf-python')

        # Extraire la température
        temp_kelvin = provider.get_temperature(
            latitude=latitude,
            longitude=longitude,
            altitude=altitude,
            datetime_obj=target_datetime
        )

        temp_celsius = provider.get_temperature_celsius(
            latitude=latitude,
            longitude=longitude,
            altitude=altitude,
            datetime_obj=target_datetime
        )

        print(f"\nPosition: {latitude}°N, {longitude}°E, {altitude}m")
        print(f"Date: {target_datetime}")
        print(f"Température: {temp_kelvin:.2f} K ({temp_celsius:.2f} °C)")

        provider.close()

    except FileNotFoundError:
        print(f"\n⚠️  Fichier WRF non trouvé: {wrf_file}")
        print("Veuillez spécifier le chemin vers un fichier WRF valide.")
    except ImportError as e:
        print(f"\n⚠️  Bibliothèque manquante: {e}")
        print("Installez avec: pip install wrf-python netCDF4")


def exemple_profil_vertical():
    """Exemple d'extraction d'un profil vertical complet."""
    print("\n" + "=" * 60)
    print("EXEMPLE 2: Profil vertical de température")
    print("=" * 60)

    wrf_file = "wrfout_d01_2024-01-01_00:00:00"

    # Coordonnées
    latitude = 42.9369
    longitude = 0.1411
    target_datetime = datetime(2024, 1, 1, 12, 0, 0)

    try:
        with WRFTemperatureProvider(wrf_file, backend='wrf-python') as provider:
            # Extraire le profil vertical jusqu'à 15 km
            altitudes, temperatures = provider.get_temperature_profile(
                latitude=latitude,
                longitude=longitude,
                datetime_obj=target_datetime,
                max_altitude=15000  # 15 km
            )

            print(f"\nPosition: {latitude}°N, {longitude}°E")
            print(f"Date: {target_datetime}")
            print(f"\nProfil vertical (premiers 10 niveaux):")
            print(f"{'Altitude (m)':>15} | {'Température (K)':>15} | {'Température (°C)':>15}")
            print("-" * 52)

            # Afficher les 10 premiers niveaux
            for i in range(min(10, len(altitudes))):
                alt = altitudes[i]
                temp_k = temperatures[i]
                temp_c = temp_k - 273.15
                print(f"{alt:15.1f} | {temp_k:15.2f} | {temp_c:15.2f}")

    except FileNotFoundError:
        print(f"\n⚠️  Fichier WRF non trouvé: {wrf_file}")
    except ImportError as e:
        print(f"\n⚠️  Bibliothèque manquante: {e}")


def exemple_xarray():
    """Exemple avec xarray comme backend alternatif."""
    print("\n" + "=" * 60)
    print("EXEMPLE 3: Utilisation avec xarray (backend alternatif)")
    print("=" * 60)

    wrf_file = "wrfout_d01_2024-01-01_00:00:00"

    latitude = 42.9369
    longitude = 0.1411
    altitude = 2877.0
    target_datetime = datetime(2024, 1, 1, 12, 0, 0)

    try:
        # Utiliser xarray au lieu de wrf-python
        provider = WRFTemperatureProvider(wrf_file, backend='xarray')

        temp_celsius = provider.get_temperature_celsius(
            latitude=latitude,
            longitude=longitude,
            altitude=altitude,
            datetime_obj=target_datetime
        )

        print(f"\nTempérature (backend xarray): {temp_celsius:.2f} °C")

        provider.close()

    except FileNotFoundError:
        print(f"\n⚠️  Fichier WRF non trouvé: {wrf_file}")
    except ImportError as e:
        print(f"\n⚠️  Bibliothèque manquante: {e}")
        print("Installez avec: pip install xarray netCDF4")


def exemple_fonction_utilitaire():
    """Exemple avec la fonction utilitaire simple."""
    print("\n" + "=" * 60)
    print("EXEMPLE 4: Fonction utilitaire get_wrf_temperature()")
    print("=" * 60)

    wrf_file = "wrfout_d01_2024-01-01_00:00:00"

    try:
        # Utilisation simplifiée avec la fonction utilitaire
        temp_kelvin = get_wrf_temperature(
            wrf_file=wrf_file,
            latitude=42.9369,
            longitude=0.1411,
            altitude=2877.0,
            datetime_obj=datetime(2024, 1, 1, 12, 0, 0),
            backend='wrf-python'
        )

        print(f"\nTempérature: {temp_kelvin:.2f} K ({temp_kelvin - 273.15:.2f} °C)")

    except FileNotFoundError:
        print(f"\n⚠️  Fichier WRF non trouvé: {wrf_file}")
    except ImportError as e:
        print(f"\n⚠️  Bibliothèque manquante: {e}")


def exemple_serie_temporelle():
    """Exemple d'extraction d'une série temporelle."""
    print("\n" + "=" * 60)
    print("EXEMPLE 5: Série temporelle de température")
    print("=" * 60)

    wrf_file = "wrfout_d01_2024-01-01_00:00:00"

    latitude = 42.9369
    longitude = 0.1411
    altitude = 2877.0

    try:
        with WRFTemperatureProvider(wrf_file, backend='wrf-python') as provider:
            print(f"\nPosition: {latitude}°N, {longitude}°E, {altitude}m")
            print(f"\nTempérature à différents moments:")
            print(f"{'Index temps':>12} | {'Température (°C)':>18}")
            print("-" * 33)

            # Extraire pour les premiers pas de temps (index 0, 1, 2, ...)
            for time_idx in range(5):  # Premiers 5 pas de temps
                try:
                    temp_celsius = provider.get_temperature_celsius(
                        latitude=latitude,
                        longitude=longitude,
                        altitude=altitude,
                        time_index=time_idx
                    )
                    print(f"{time_idx:12d} | {temp_celsius:18.2f}")
                except Exception as e:
                    print(f"{time_idx:12d} | Erreur: {e}")
                    break

    except FileNotFoundError:
        print(f"\n⚠️  Fichier WRF non trouvé: {wrf_file}")
    except ImportError as e:
        print(f"\n⚠️  Bibliothèque manquante: {e}")


if __name__ == "__main__":
    print("\n" + "🌡️ " * 20)
    print("EXEMPLES D'UTILISATION: WRF Temperature Provider")
    print("🌡️ " * 20 + "\n")

    print("📝 Note: Ces exemples nécessitent un fichier WRF valide.")
    print("   Adaptez le chemin 'wrf_file' à votre configuration.\n")

    # Exécuter tous les exemples
    exemple_basic()
    exemple_profil_vertical()
    exemple_xarray()
    exemple_fonction_utilitaire()
    exemple_serie_temporelle()

    print("\n" + "=" * 60)
    print("INSTALLATION DES BIBLIOTHÈQUES")
    print("=" * 60)
    print("\nPour utiliser ce module, installez les dépendances:")
    print("\n  Option 1 (recommandée): wrf-python")
    print("    pip install wrf-python netCDF4")
    print("\n  Option 2 (alternative): xarray")
    print("    pip install xarray netCDF4")
    print("\n" + "=" * 60 + "\n")
