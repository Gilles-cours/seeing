"""
Module pour calculer les prévisions de seeing astronomique.

Le seeing est principalement affecté par :
- La turbulence atmosphérique (liée aux gradients de température)
- Le vent en altitude (jet stream)
- L'humidité relative
- La stabilité atmosphérique
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional
from enum import Enum


class SeeingQuality(Enum):
    """Qualité du seeing en arcsec"""
    EXCELLENT = (0.0, 0.8)    # < 0.8"
    VERY_GOOD = (0.8, 1.2)    # 0.8" - 1.2"
    GOOD = (1.2, 1.8)         # 1.2" - 1.8"
    AVERAGE = (1.8, 2.5)      # 1.8" - 2.5"
    POOR = (2.5, 3.5)         # 2.5" - 3.5"
    VERY_POOR = (3.5, 100)    # > 3.5"

    @classmethod
    def from_value(cls, seeing_arcsec: float) -> 'SeeingQuality':
        """Retourne la qualité à partir d'une valeur en arcsec"""
        for quality in cls:
            min_val, max_val = quality.value
            if min_val <= seeing_arcsec < max_val:
                return quality
        return cls.VERY_POOR


class SeeingForecaster:
    """
    Calcule les prévisions de seeing basées sur les données météorologiques.

    Le seeing est estimé en utilisant plusieurs paramètres atmosphériques.
    """

    def __init__(self, site_elevation: float = 0):
        """
        Initialise le calculateur de seeing.

        Args:
            site_elevation: Altitude du site d'observation en mètres
        """
        self.site_elevation = site_elevation

    def calculate_seeing(self, weather_data: pd.DataFrame) -> pd.DataFrame:
        """
        Calcule le seeing prévu à partir des données météo.

        Args:
            weather_data: DataFrame avec les données météorologiques horaires

        Returns:
            DataFrame avec les prévisions de seeing (en arcsec)
        """
        result = pd.DataFrame(index=weather_data.index)

        # Calculer les différents facteurs contribuant au seeing
        wind_factor = self._calculate_wind_factor(weather_data)
        temperature_factor = self._calculate_temperature_factor(weather_data)
        humidity_factor = self._calculate_humidity_factor(weather_data)
        cloud_factor = self._calculate_cloud_factor(weather_data)

        # Formule empirique combinant les facteurs
        # Valeur de base du seeing (arcsec)
        base_seeing = 1.2

        # Combinaison pondérée des facteurs
        seeing_arcsec = (
            base_seeing +
            wind_factor * 0.4 +
            temperature_factor * 0.3 +
            humidity_factor * 0.2 +
            cloud_factor * 0.1
        )

        # Limiter les valeurs entre 0.3" et 6.0"
        seeing_arcsec = np.clip(seeing_arcsec, 0.3, 6.0)

        result["seeing_arcsec"] = seeing_arcsec
        result["seeing_quality"] = seeing_arcsec.apply(
            lambda x: SeeingQuality.from_value(x).name
        )

        # Ajouter les facteurs individuels pour analyse
        result["wind_factor"] = wind_factor
        result["temperature_factor"] = temperature_factor
        result["humidity_factor"] = humidity_factor
        result["cloud_factor"] = cloud_factor

        # Score de qualité (0-100, 100 = excellent)
        result["quality_score"] = self._calculate_quality_score(seeing_arcsec)

        return result

    def _calculate_wind_factor(self, data: pd.DataFrame) -> pd.Series:
        """
        Calcule le facteur de turbulence lié au vent.
        Le vent en altitude crée de la turbulence atmosphérique.
        """
        wind_factor = pd.Series(0.0, index=data.index)

        # Vent au sol (10m)
        if "windspeed_10m" in data.columns:
            # Vent modéré au sol est OK, vent fort est mauvais
            wind_10m = data["windspeed_10m"].fillna(0)
            wind_factor += (wind_10m / 50.0) * 0.5  # Normaliser par 50 km/h

        # Vent en altitude (plus important pour le seeing)
        altitude_winds = []
        for height in [80, 120, 180]:
            col = f"windspeed_{height}m"
            if col in data.columns:
                altitude_winds.append(data[col].fillna(0))

        if altitude_winds:
            # Moyenne des vents en altitude
            avg_altitude_wind = pd.concat(altitude_winds, axis=1).mean(axis=1)
            # Le vent en altitude a un impact plus important
            wind_factor += (avg_altitude_wind / 100.0) * 1.5

        return wind_factor

    def _calculate_temperature_factor(self, data: pd.DataFrame) -> pd.Series:
        """
        Calcule le facteur lié aux gradients de température.
        Les forts gradients créent de la turbulence.
        """
        temp_factor = pd.Series(0.0, index=data.index)

        # Gradient de température vertical
        if "temperature_2m" in data.columns:
            temps = []
            for height in ["2m", "80m", "120m", "180m"]:
                col = f"temperature_{height}" if height != "2m" else "temperature_2m"
                if col in data.columns:
                    temps.append(data[col].fillna(data[col].mean()))

            if len(temps) >= 2:
                # Calculer le gradient vertical
                temp_diff = temps[-1] - temps[0]  # Différence entre haute et basse altitude
                # Un gradient fort (en valeur absolue) indique de la turbulence
                temp_factor = np.abs(temp_diff) / 10.0  # Normaliser

        return temp_factor

    def _calculate_humidity_factor(self, data: pd.DataFrame) -> pd.Series:
        """
        Calcule le facteur lié à l'humidité.
        Forte humidité = mauvais seeing et risque de condensation.
        """
        humidity_factor = pd.Series(0.0, index=data.index)

        if "relativehumidity_2m" in data.columns:
            humidity = data["relativehumidity_2m"].fillna(50)
            # Humidité > 80% est problématique
            humidity_factor = np.maximum(0, (humidity - 50) / 50.0)

        return humidity_factor

    def _calculate_cloud_factor(self, data: pd.DataFrame) -> pd.Series:
        """
        Calcule le facteur lié à la couverture nuageuse.
        Nuages = mauvais seeing et observation impossible.
        """
        cloud_factor = pd.Series(0.0, index=data.index)

        if "cloudcover" in data.columns:
            clouds = data["cloudcover"].fillna(0)
            # Couverture nuageuse directement proportionnelle
            cloud_factor = clouds / 50.0  # Normaliser

        return cloud_factor

    def _calculate_quality_score(self, seeing_arcsec: pd.Series) -> pd.Series:
        """
        Convertit le seeing en score de qualité (0-100).
        100 = excellent (< 0.8"), 0 = très mauvais (> 4")
        """
        # Fonction inverse : meilleur seeing = score plus élevé
        # Utiliser une fonction logarithmique inversée
        score = 100 * np.exp(-seeing_arcsec / 1.5)
        return np.clip(score, 0, 100)

    def get_best_observing_times(
        self,
        seeing_forecast: pd.DataFrame,
        max_seeing_arcsec: float = 2.0,
        min_duration_hours: int = 2
    ) -> pd.DataFrame:
        """
        Identifie les meilleures périodes d'observation.

        Args:
            seeing_forecast: DataFrame avec les prévisions de seeing
            max_seeing_arcsec: Seeing maximum acceptable (arcsec)
            min_duration_hours: Durée minimum continue (heures)

        Returns:
            DataFrame avec les périodes recommandées
        """
        # Identifier les périodes avec bon seeing
        good_seeing = seeing_forecast["seeing_arcsec"] <= max_seeing_arcsec

        # Trouver les périodes continues
        periods = []
        start_time = None
        duration = 0

        for idx, is_good in good_seeing.items():
            if is_good:
                if start_time is None:
                    start_time = idx
                duration += 1
            else:
                if start_time is not None and duration >= min_duration_hours:
                    periods.append({
                        "start": start_time,
                        "end": idx,
                        "duration_hours": duration,
                        "avg_seeing": seeing_forecast.loc[start_time:idx, "seeing_arcsec"].mean(),
                        "best_seeing": seeing_forecast.loc[start_time:idx, "seeing_arcsec"].min(),
                    })
                start_time = None
                duration = 0

        # Ajouter la dernière période si elle est en cours
        if start_time is not None and duration >= min_duration_hours:
            periods.append({
                "start": start_time,
                "end": seeing_forecast.index[-1],
                "duration_hours": duration,
                "avg_seeing": seeing_forecast.loc[start_time:, "seeing_arcsec"].mean(),
                "best_seeing": seeing_forecast.loc[start_time:, "seeing_arcsec"].min(),
            })

        return pd.DataFrame(periods)

    def generate_summary(self, seeing_forecast: pd.DataFrame) -> Dict:
        """
        Génère un résumé des prévisions de seeing.

        Args:
            seeing_forecast: DataFrame avec les prévisions

        Returns:
            Dictionnaire avec statistiques résumées
        """
        return {
            "avg_seeing_arcsec": seeing_forecast["seeing_arcsec"].mean(),
            "best_seeing_arcsec": seeing_forecast["seeing_arcsec"].min(),
            "worst_seeing_arcsec": seeing_forecast["seeing_arcsec"].max(),
            "avg_quality_score": seeing_forecast["quality_score"].mean(),
            "hours_excellent": (seeing_forecast["seeing_quality"] == "EXCELLENT").sum(),
            "hours_very_good": (seeing_forecast["seeing_quality"] == "VERY_GOOD").sum(),
            "hours_good": (seeing_forecast["seeing_quality"] == "GOOD").sum(),
            "hours_usable": (seeing_forecast["seeing_arcsec"] <= 2.5).sum(),
            "best_time": seeing_forecast["seeing_arcsec"].idxmin(),
            "best_time_value": seeing_forecast["seeing_arcsec"].min(),
        }
