"""
Module pour accéder aux données de modèles météorologiques
Utilise l'API Open-Meteo pour obtenir des données de plusieurs modèles (GFS, ECMWF, etc.)
"""

import requests
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import pandas as pd


class WeatherDataProvider:
    """
    Fournisseur de données météorologiques pour les prévisions astronomiques.

    Utilise l'API Open-Meteo pour accéder aux données de plusieurs modèles
    météorologiques incluant GFS, ECMWF, et d'autres.
    """

    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    # Paramètres importants pour le seeing astronomique
    SEEING_PARAMS = [
        "temperature_2m",           # Température au sol
        "relativehumidity_2m",      # Humidité relative
        "dewpoint_2m",              # Point de rosée
        "surface_pressure",         # Pression au sol
        "cloudcover",               # Couverture nuageuse
        "windspeed_10m",            # Vitesse du vent à 10m
        "winddirection_10m",        # Direction du vent à 10m
        "windspeed_80m",            # Vitesse du vent à 80m
        "windspeed_120m",           # Vitesse du vent à 120m
        "windspeed_180m",           # Vitesse du vent à 180m
        "temperature_80m",          # Température à 80m
        "temperature_120m",         # Température à 120m
        "temperature_180m",         # Température à 180m
    ]

    def __init__(self, latitude: float, longitude: float, elevation: Optional[float] = None):
        """
        Initialise le fournisseur de données météo.

        Args:
            latitude: Latitude du site d'observation (degrés décimaux)
            longitude: Longitude du site d'observation (degrés décimaux)
            elevation: Altitude du site (mètres) - optionnel
        """
        self.latitude = latitude
        self.longitude = longitude
        self.elevation = elevation

    def get_forecast_data(
        self,
        days: int = 7,
        hourly_params: Optional[List[str]] = None,
        model: str = "best_match"
    ) -> pd.DataFrame:
        """
        Récupère les données de prévision météorologique.

        Args:
            days: Nombre de jours de prévision (1-16)
            hourly_params: Liste des paramètres horaires à récupérer
            model: Modèle météo à utiliser ('best_match', 'ecmwf_ifs04', 'gfs_seamless', etc.)

        Returns:
            DataFrame pandas avec les données horaires
        """
        if hourly_params is None:
            hourly_params = self.SEEING_PARAMS

        params = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "hourly": ",".join(hourly_params),
            "forecast_days": min(days, 16),
            "timezone": "auto",
        }

        if self.elevation is not None:
            params["elevation"] = self.elevation

        if model != "best_match":
            params["models"] = model

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Convertir en DataFrame
            hourly_data = data.get("hourly", {})
            if not hourly_data:
                raise ValueError("Aucune donnée horaire reçue")

            df = pd.DataFrame(hourly_data)
            df["time"] = pd.to_datetime(df["time"])
            df.set_index("time", inplace=True)

            return df

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Erreur lors de la récupération des données: {e}")
        except (KeyError, ValueError) as e:
            raise ValueError(f"Erreur lors du traitement des données: {e}")

    def get_current_conditions(self) -> Dict:
        """
        Récupère les conditions météorologiques actuelles.

        Returns:
            Dictionnaire avec les conditions actuelles
        """
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "current": "temperature_2m,relativehumidity_2m,cloudcover,windspeed_10m,pressure_msl",
            "timezone": "auto",
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            return data.get("current", {})

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Erreur lors de la récupération des conditions actuelles: {e}")

    def get_pressure_levels_data(
        self,
        days: int = 7,
        pressure_levels: Optional[List[int]] = None
    ) -> pd.DataFrame:
        """
        Récupère les données des niveaux de pression atmosphérique.
        Important pour calculer le seeing en haute altitude.

        Args:
            days: Nombre de jours de prévision
            pressure_levels: Niveaux de pression en hPa (ex: [1000, 850, 700, 500, 300])

        Returns:
            DataFrame avec les données par niveau de pression
        """
        if pressure_levels is None:
            pressure_levels = [850, 700, 500, 300, 200]  # Niveaux standards

        # Open-Meteo supporte les données de niveaux de pression
        url = "https://api.open-meteo.com/v1/forecast"

        # Construire les paramètres pour chaque niveau
        pressure_params = []
        for level in pressure_levels:
            pressure_params.extend([
                f"temperature_{level}hPa",
                f"windspeed_{level}hPa",
                f"winddirection_{level}hPa",
            ])

        params = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "hourly": ",".join(pressure_params),
            "forecast_days": min(days, 16),
            "timezone": "auto",
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            hourly_data = data.get("hourly", {})
            if not hourly_data:
                return pd.DataFrame()

            df = pd.DataFrame(hourly_data)
            df["time"] = pd.to_datetime(df["time"])
            df.set_index("time", inplace=True)

            return df

        except requests.exceptions.RequestException as e:
            print(f"Avertissement: Impossible de récupérer les données de pression: {e}")
            return pd.DataFrame()

    def get_astronomical_data(self, days: int = 7) -> pd.DataFrame:
        """
        Récupère les données astronomiques (lever/coucher du soleil et de la lune).

        Args:
            days: Nombre de jours

        Returns:
            DataFrame avec les données astronomiques
        """
        end_date = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
        start_date = datetime.now().strftime("%Y-%m-%d")

        params = {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "daily": "sunrise,sunset,moonrise,moonset,moon_phase",
            "timezone": "auto",
            "start_date": start_date,
            "end_date": end_date,
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            daily_data = data.get("daily", {})
            if not daily_data:
                raise ValueError("Aucune donnée astronomique reçue")

            df = pd.DataFrame(daily_data)
            df["time"] = pd.to_datetime(df["time"])
            df.set_index("time", inplace=True)

            return df

        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Erreur lors de la récupération des données astronomiques: {e}")
