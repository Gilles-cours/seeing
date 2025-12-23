"""
Module pour extraire la température depuis les fichiers de sortie du modèle WRF.
Deux approches sont proposées : wrf-python (recommandé) et xarray.
"""

import numpy as np
from typing import Optional, Union, Tuple
from datetime import datetime
from pathlib import Path


class WRFTemperatureProvider:
    """
    Fournisseur de données de température depuis les fichiers WRF.

    Utilise wrf-python (recommandé) ou xarray pour lire les fichiers NetCDF
    de sortie du modèle WRF et extraire la température à des coordonnées spécifiques.

    Exemple:
        >>> wrf_provider = WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00')
        >>> temp = wrf_provider.get_temperature(
        ...     latitude=42.9369,
        ...     longitude=0.1411,
        ...     altitude=2877.0,
        ...     datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
        ... )
        >>> print(f"Température: {temp:.2f} K")
    """

    def __init__(self, wrf_file_path: Union[str, Path], backend: str = 'wrf-python'):
        """
        Initialise le fournisseur de données WRF.

        Args:
            wrf_file_path: Chemin vers le fichier WRF NetCDF (wrfout_*)
            backend: 'wrf-python' (recommandé) ou 'xarray'

        Raises:
            FileNotFoundError: Si le fichier n'existe pas
            ImportError: Si la bibliothèque backend n'est pas installée
        """
        self.wrf_file_path = Path(wrf_file_path)
        self.backend = backend

        if not self.wrf_file_path.exists():
            raise FileNotFoundError(f"Fichier WRF non trouvé: {wrf_file_path}")

        # Charger le fichier selon le backend
        if backend == 'wrf-python':
            try:
                import netCDF4
                from wrf import getvar, interpline, ll_to_xy, ALL_TIMES
                self.wrf_module = __import__('wrf')
                self.ncfile = netCDF4.Dataset(str(self.wrf_file_path))
            except ImportError as e:
                raise ImportError(
                    "wrf-python n'est pas installé. "
                    "Installez avec: pip install wrf-python netCDF4"
                ) from e

        elif backend == 'xarray':
            try:
                import xarray as xr
                self.ds = xr.open_dataset(str(self.wrf_file_path))
            except ImportError as e:
                raise ImportError(
                    "xarray n'est pas installé. "
                    "Installez avec: pip install xarray netCDF4"
                ) from e
        else:
            raise ValueError(f"Backend non supporté: {backend}. Utilisez 'wrf-python' ou 'xarray'")

    def get_temperature(
        self,
        latitude: float,
        longitude: float,
        altitude: float,
        datetime_obj: Optional[datetime] = None,
        time_index: Optional[int] = None
    ) -> float:
        """
        Extrait la température à une position et un temps donnés.

        Args:
            latitude: Latitude en degrés décimaux
            longitude: Longitude en degrés décimaux
            altitude: Altitude en mètres au-dessus du niveau de la mer
            datetime_obj: Date et heure (optionnel si time_index fourni)
            time_index: Index temporel dans le fichier (optionnel si datetime_obj fourni)

        Returns:
            Température en Kelvin

        Raises:
            ValueError: Si ni datetime_obj ni time_index ne sont fournis
        """
        if self.backend == 'wrf-python':
            return self._get_temperature_wrfpython(
                latitude, longitude, altitude, datetime_obj, time_index
            )
        else:
            return self._get_temperature_xarray(
                latitude, longitude, altitude, datetime_obj, time_index
            )

    def _get_temperature_wrfpython(
        self,
        latitude: float,
        longitude: float,
        altitude: float,
        datetime_obj: Optional[datetime],
        time_index: Optional[int]
    ) -> float:
        """
        Extraction avec wrf-python (méthode recommandée).
        """
        from wrf import getvar, interplevel, ll_to_xy

        # Déterminer l'index temporel
        if time_index is None and datetime_obj is None:
            raise ValueError("Fournir soit datetime_obj soit time_index")

        if time_index is None:
            time_index = self._find_time_index(datetime_obj)

        # Extraire la température (T en Kelvin)
        tk = getvar(self.ncfile, "tk", timeidx=time_index)

        # Extraire la géopotentielle (height en mètres)
        height = getvar(self.ncfile, "z", timeidx=time_index)

        # Convertir lat/lon en indices de grille
        xy = ll_to_xy(self.ncfile, latitude, longitude)
        x_idx = int(xy[0])
        y_idx = int(xy[1])

        # Interpoler la température à l'altitude demandée
        # Extraire le profil vertical à cette position
        temp_profile = tk[:, y_idx, x_idx].values
        height_profile = height[:, y_idx, x_idx].values

        # Interpolation linéaire
        temperature = np.interp(altitude, height_profile, temp_profile)

        return float(temperature)

    def _get_temperature_xarray(
        self,
        latitude: float,
        longitude: float,
        altitude: float,
        datetime_obj: Optional[datetime],
        time_index: Optional[int]
    ) -> float:
        """
        Extraction avec xarray (approche alternative).
        """
        # Déterminer l'index temporel
        if time_index is None and datetime_obj is None:
            raise ValueError("Fournir soit datetime_obj soit time_index")

        if time_index is None:
            time_index = self._find_time_index(datetime_obj)

        # Extraire la température perturbée et de base
        T = self.ds['T'].isel(Time=time_index)  # Température potentielle perturbée

        # Calculer la température potentielle complète
        # T_complete = T + T00 (où T00 = 300K généralement)
        T00 = 300.0  # Température de référence (K)
        theta = T + T00

        # Extraire la pression (P + PB)
        P = self.ds['P'].isel(Time=time_index)
        PB = self.ds['PB'].isel(Time=time_index)
        pressure = P + PB  # Pression en Pa

        # Calculer la géopotentielle pour obtenir l'altitude
        PH = self.ds['PH'].isel(Time=time_index)
        PHB = self.ds['PHB'].isel(Time=time_index)
        geopotential = PH + PHB
        height = geopotential / 9.81  # Hauteur en mètres

        # Dé-stagger la hauteur (moyenne entre niveaux)
        height_destagger = (height[:-1] + height[1:]) / 2.0

        # Trouver le point de grille le plus proche
        lat_2d = self.ds['XLAT'].isel(Time=time_index)
        lon_2d = self.ds['XLONG'].isel(Time=time_index)

        # Calculer la distance à chaque point de grille
        distances = np.sqrt(
            (lat_2d - latitude)**2 + (lon_2d - longitude)**2
        )

        # Trouver les indices du point le plus proche
        min_idx = distances.argmin()
        y_idx, x_idx = np.unravel_index(min_idx, distances.shape)
        y_idx = int(y_idx)
        x_idx = int(x_idx)

        # Extraire les profils verticaux
        theta_profile = theta[:, y_idx, x_idx].values
        pressure_profile = pressure[:, y_idx, x_idx].values
        height_profile = height_destagger[:, y_idx, x_idx].values

        # Convertir température potentielle en température (Kelvin)
        # T = theta * (P/P0)^(R/cp)
        # où P0 = 100000 Pa, R/cp = 0.2854
        P0 = 100000.0  # Pression de référence (Pa)
        R_cp = 0.2854
        temp_profile = theta_profile * (pressure_profile / P0)**R_cp

        # Interpoler à l'altitude demandée
        temperature = np.interp(altitude, height_profile, temp_profile)

        return float(temperature)

    def _find_time_index(self, datetime_obj: datetime) -> int:
        """
        Trouve l'index temporel le plus proche d'une date/heure donnée.

        Args:
            datetime_obj: Date et heure recherchée

        Returns:
            Index du temps le plus proche
        """
        if self.backend == 'wrf-python':
            times = self.ncfile.variables['Times'][:]
            # Convertir les bytes en string puis en datetime
            import numpy as np
            time_strings = [''.join(t.decode('utf-8') for t in time) for time in times]
        else:
            time_strings = self.ds['Times'].values
            if isinstance(time_strings[0], bytes):
                time_strings = [t.decode('utf-8') for t in time_strings]

        # Convertir en datetime
        wrf_times = [
            datetime.strptime(ts.replace('_', ' '), '%Y-%m-%d %H:%M:%S')
            for ts in time_strings
        ]

        # Trouver le temps le plus proche
        time_diffs = [abs((t - datetime_obj).total_seconds()) for t in wrf_times]
        return int(np.argmin(time_diffs))

    def get_temperature_celsius(
        self,
        latitude: float,
        longitude: float,
        altitude: float,
        datetime_obj: Optional[datetime] = None,
        time_index: Optional[int] = None
    ) -> float:
        """
        Extrait la température en degrés Celsius.

        Args:
            latitude: Latitude en degrés décimaux
            longitude: Longitude en degrés décimaux
            altitude: Altitude en mètres
            datetime_obj: Date et heure (optionnel)
            time_index: Index temporel (optionnel)

        Returns:
            Température en degrés Celsius
        """
        temp_kelvin = self.get_temperature(
            latitude, longitude, altitude, datetime_obj, time_index
        )
        return temp_kelvin - 273.15

    def get_temperature_profile(
        self,
        latitude: float,
        longitude: float,
        datetime_obj: Optional[datetime] = None,
        time_index: Optional[int] = None,
        max_altitude: Optional[float] = None
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extrait un profil vertical complet de température.

        Args:
            latitude: Latitude en degrés décimaux
            longitude: Longitude en degrés décimaux
            datetime_obj: Date et heure (optionnel)
            time_index: Index temporel (optionnel)
            max_altitude: Altitude maximale en mètres (optionnel)

        Returns:
            Tuple (altitudes, temperatures) en (mètres, Kelvin)
        """
        if self.backend == 'wrf-python':
            from wrf import getvar, ll_to_xy

            if time_index is None and datetime_obj is None:
                raise ValueError("Fournir soit datetime_obj soit time_index")

            if time_index is None:
                time_index = self._find_time_index(datetime_obj)

            # Extraire les variables
            tk = getvar(self.ncfile, "tk", timeidx=time_index)
            height = getvar(self.ncfile, "z", timeidx=time_index)

            # Convertir lat/lon en indices
            xy = ll_to_xy(self.ncfile, latitude, longitude)
            x_idx = int(xy[0])
            y_idx = int(xy[1])

            # Extraire les profils
            temp_profile = tk[:, y_idx, x_idx].values
            height_profile = height[:, y_idx, x_idx].values

        else:  # xarray
            if time_index is None:
                time_index = self._find_time_index(datetime_obj)

            # Calculer température et hauteur (logique similaire à _get_temperature_xarray)
            T = self.ds['T'].isel(Time=time_index)
            T00 = 300.0
            theta = T + T00

            P = self.ds['P'].isel(Time=time_index)
            PB = self.ds['PB'].isel(Time=time_index)
            pressure = P + PB

            PH = self.ds['PH'].isel(Time=time_index)
            PHB = self.ds['PHB'].isel(Time=time_index)
            height = (PH + PHB) / 9.81
            height_destagger = (height[:-1] + height[1:]) / 2.0

            # Trouver point le plus proche
            lat_2d = self.ds['XLAT'].isel(Time=time_index)
            lon_2d = self.ds['XLONG'].isel(Time=time_index)
            distances = np.sqrt((lat_2d - latitude)**2 + (lon_2d - longitude)**2)
            min_idx = distances.argmin()
            y_idx, x_idx = np.unravel_index(min_idx, distances.shape)

            # Extraire profils
            theta_profile = theta[:, int(y_idx), int(x_idx)].values
            pressure_profile = pressure[:, int(y_idx), int(x_idx)].values
            height_profile = height_destagger[:, int(y_idx), int(x_idx)].values

            # Convertir en température
            P0 = 100000.0
            R_cp = 0.2854
            temp_profile = theta_profile * (pressure_profile / P0)**R_cp

        # Filtrer par altitude maximale si spécifié
        if max_altitude is not None:
            mask = height_profile <= max_altitude
            height_profile = height_profile[mask]
            temp_profile = temp_profile[mask]

        return height_profile, temp_profile

    def close(self):
        """Ferme le fichier WRF."""
        if self.backend == 'wrf-python':
            self.ncfile.close()
        else:
            self.ds.close()

    def __enter__(self):
        """Support du context manager."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Fermeture automatique avec context manager."""
        self.close()


# Fonction utilitaire simple pour un usage rapide
def get_wrf_temperature(
    wrf_file: str,
    latitude: float,
    longitude: float,
    altitude: float,
    datetime_obj: datetime,
    backend: str = 'wrf-python'
) -> float:
    """
    Fonction utilitaire simple pour extraire la température depuis un fichier WRF.

    Args:
        wrf_file: Chemin vers le fichier WRF NetCDF
        latitude: Latitude en degrés décimaux
        longitude: Longitude en degrés décimaux
        altitude: Altitude en mètres
        datetime_obj: Date et heure
        backend: 'wrf-python' ou 'xarray'

    Returns:
        Température en Kelvin

    Exemple:
        >>> from datetime import datetime
        >>> temp = get_wrf_temperature(
        ...     'wrfout_d01_2024-01-01_00:00:00',
        ...     latitude=42.9369,
        ...     longitude=0.1411,
        ...     altitude=2877.0,
        ...     datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
        ... )
        >>> print(f"Température: {temp:.2f} K ({temp - 273.15:.2f} °C)")
    """
    with WRFTemperatureProvider(wrf_file, backend=backend) as provider:
        return provider.get_temperature(latitude, longitude, altitude, datetime_obj)
