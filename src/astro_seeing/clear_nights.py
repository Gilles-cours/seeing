"""
Module pour prévoir les nuits claires pour l'observation astronomique.

Une nuit claire nécessite :
- Faible couverture nuageuse
- Faible humidité
- Pas de précipitations
- Optionnellement : absence de lune ou lune basse
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, time


class ClearNightForecaster:
    """
    Prévoit les nuits claires optimales pour l'observation astronomique.
    """

    def __init__(self, min_hours_after_sunset: float = 1.0, min_hours_before_sunrise: float = 1.0):
        """
        Initialise le prévisionniste de nuits claires.

        Args:
            min_hours_after_sunset: Heures minimum après le coucher du soleil
            min_hours_before_sunrise: Heures minimum avant le lever du soleil
        """
        self.min_hours_after_sunset = min_hours_after_sunset
        self.min_hours_before_sunrise = min_hours_before_sunrise

    def analyze_night_quality(
        self,
        weather_data: pd.DataFrame,
        astronomical_data: Optional[pd.DataFrame] = None
    ) -> pd.DataFrame:
        """
        Analyse la qualité des nuits pour l'observation.

        Args:
            weather_data: DataFrame avec données météo horaires
            astronomical_data: DataFrame optionnel avec données astronomiques (coucher/lever soleil)

        Returns:
            DataFrame avec scores de qualité pour chaque heure nocturne
        """
        result = pd.DataFrame(index=weather_data.index)

        # Calculer les scores pour différents critères
        cloud_score = self._calculate_cloud_score(weather_data)
        humidity_score = self._calculate_humidity_score(weather_data)
        wind_score = self._calculate_wind_score(weather_data)
        transparency_score = self._calculate_transparency_score(weather_data)

        # Score global (0-100, 100 = parfait)
        result["night_quality_score"] = (
            cloud_score * 0.40 +          # Nuages = critère le plus important
            humidity_score * 0.25 +        # Humidité
            transparency_score * 0.20 +    # Transparence atmosphérique
            wind_score * 0.15              # Vent (stabilité)
        )

        # Scores individuels pour analyse
        result["cloud_score"] = cloud_score
        result["humidity_score"] = humidity_score
        result["wind_score"] = wind_score
        result["transparency_score"] = transparency_score

        # Indicateur binaire : nuit utilisable ou non
        result["is_clear"] = result["night_quality_score"] >= 60
        result["is_excellent"] = result["night_quality_score"] >= 85

        # Ajouter des informations sur les nuages et l'humidité
        if "cloudcover" in weather_data.columns:
            result["cloudcover"] = weather_data["cloudcover"]

        if "relativehumidity_2m" in weather_data.columns:
            result["humidity"] = weather_data["relativehumidity_2m"]

        return result

    def _calculate_cloud_score(self, data: pd.DataFrame) -> pd.Series:
        """
        Score basé sur la couverture nuageuse (0-100).
        0% nuages = 100 points, 100% nuages = 0 points.
        """
        if "cloudcover" not in data.columns:
            return pd.Series(50.0, index=data.index)  # Score neutre par défaut

        cloudcover = data["cloudcover"].fillna(100)  # Prudent: assumer nuageux si manquant
        # Score inverse : moins de nuages = meilleur score
        return 100 - cloudcover

    def _calculate_humidity_score(self, data: pd.DataFrame) -> pd.Series:
        """
        Score basé sur l'humidité relative (0-100).
        Faible humidité = bon, forte humidité = mauvais (condensation).
        """
        if "relativehumidity_2m" not in data.columns:
            return pd.Series(50.0, index=data.index)

        humidity = data["relativehumidity_2m"].fillna(80)
        # Score décroissant avec l'humidité
        # < 30% = excellent, > 80% = mauvais
        score = np.clip(100 - (humidity - 30) * 2, 0, 100)
        return score

    def _calculate_wind_score(self, data: pd.DataFrame) -> pd.Series:
        """
        Score basé sur le vent (0-100).
        Vent modéré OK, vent fort = problématique pour le suivi.
        """
        if "windspeed_10m" not in data.columns:
            return pd.Series(70.0, index=data.index)

        windspeed = data["windspeed_10m"].fillna(0)
        # Vent < 20 km/h = bon, > 40 km/h = problématique
        score = np.clip(100 - (windspeed - 10) * 2.5, 0, 100)
        return score

    def _calculate_transparency_score(self, data: pd.DataFrame) -> pd.Series:
        """
        Score de transparence atmosphérique basé sur l'humidité et la pression.
        Haute pression + faible humidité = bonne transparence.
        """
        score = pd.Series(70.0, index=data.index)  # Score de base

        # La pression atmosphérique affecte la transparence
        if "surface_pressure" in data.columns:
            pressure = data["surface_pressure"].fillna(1013)
            # Normaliser autour de 1013 hPa
            pressure_factor = 50 + (pressure - 1013) * 2
            score = score * 0.5 + np.clip(pressure_factor, 0, 100) * 0.5

        # L'humidité réduit la transparence
        if "relativehumidity_2m" in data.columns:
            humidity = data["relativehumidity_2m"].fillna(70)
            humidity_penalty = np.maximum(0, humidity - 50) / 50
            score = score * (1 - humidity_penalty * 0.3)

        return np.clip(score, 0, 100)

    def get_clear_nights_summary(
        self,
        night_quality: pd.DataFrame,
        min_quality_score: float = 60,
        min_consecutive_hours: int = 3
    ) -> pd.DataFrame:
        """
        Résume les nuits claires prévues.

        Args:
            night_quality: DataFrame avec scores de qualité
            min_quality_score: Score minimum pour considérer la nuit comme claire
            min_consecutive_hours: Heures consécutives minimum

        Returns:
            DataFrame avec résumé par jour
        """
        # Grouper par jour
        daily_summary = []

        for date, group in night_quality.groupby(night_quality.index.date):
            # Filtrer les heures nocturnes (approximation: 18h-6h)
            night_hours = group.between_time("18:00", "23:59").append(
                group.between_time("00:00", "06:00")
            )

            if len(night_hours) == 0:
                continue

            # Calculer les statistiques de la nuit
            clear_hours = (night_hours["night_quality_score"] >= min_quality_score).sum()
            total_night_hours = len(night_hours)

            # Trouver la plus longue période continue
            max_consecutive = self._find_max_consecutive_hours(
                night_hours["night_quality_score"] >= min_quality_score
            )

            summary = {
                "date": date,
                "total_hours": total_night_hours,
                "clear_hours": clear_hours,
                "clear_percentage": (clear_hours / total_night_hours * 100) if total_night_hours > 0 else 0,
                "max_consecutive_clear_hours": max_consecutive,
                "avg_quality_score": night_hours["night_quality_score"].mean(),
                "best_quality_score": night_hours["night_quality_score"].max(),
                "avg_cloudcover": night_hours["cloudcover"].mean() if "cloudcover" in night_hours else None,
                "is_observing_night": (
                    clear_hours >= min_consecutive_hours and
                    max_consecutive >= min_consecutive_hours
                ),
            }

            daily_summary.append(summary)

        return pd.DataFrame(daily_summary)

    def _find_max_consecutive_hours(self, boolean_series: pd.Series) -> int:
        """Trouve le nombre maximum d'heures consécutives True."""
        max_count = 0
        current_count = 0

        for value in boolean_series:
            if value:
                current_count += 1
                max_count = max(max_count, current_count)
            else:
                current_count = 0

        return max_count

    def predict_clear_nights_count(
        self,
        night_quality: pd.DataFrame,
        days: int = 7,
        min_quality_score: float = 60,
        min_clear_hours: int = 4
    ) -> Dict:
        """
        Prédit le nombre de nuits claires sur une période.

        Args:
            night_quality: DataFrame avec qualité des nuits
            days: Nombre de jours à analyser
            min_quality_score: Score minimum
            min_clear_hours: Heures claires minimum par nuit

        Returns:
            Dictionnaire avec statistiques
        """
        summary = self.get_clear_nights_summary(
            night_quality,
            min_quality_score=min_quality_score,
            min_consecutive_hours=min_clear_hours
        )

        if summary.empty:
            return {
                "total_nights_analyzed": 0,
                "clear_nights": 0,
                "partially_clear_nights": 0,
                "cloudy_nights": 0,
                "clear_night_percentage": 0.0,
                "total_clear_hours": 0,
                "avg_clear_hours_per_night": 0.0,
            }

        observing_nights = summary[summary["is_observing_night"] == True]
        partial_nights = summary[
            (summary["is_observing_night"] == False) &
            (summary["clear_hours"] > 0)
        ]
        cloudy_nights = summary[summary["clear_hours"] == 0]

        return {
            "total_nights_analyzed": len(summary),
            "clear_nights": len(observing_nights),
            "partially_clear_nights": len(partial_nights),
            "cloudy_nights": len(cloudy_nights),
            "clear_night_percentage": (len(observing_nights) / len(summary) * 100) if len(summary) > 0 else 0,
            "total_clear_hours": summary["clear_hours"].sum(),
            "avg_clear_hours_per_night": summary["clear_hours"].mean(),
            "best_nights": observing_nights.nlargest(3, "avg_quality_score")[
                ["date", "avg_quality_score", "clear_hours"]
            ].to_dict("records") if len(observing_nights) > 0 else [],
        }

    def get_tonight_forecast(self, night_quality: pd.DataFrame) -> Dict:
        """
        Obtient les prévisions pour cette nuit.

        Args:
            night_quality: DataFrame avec qualité des nuits

        Returns:
            Dictionnaire avec prévisions de cette nuit
        """
        now = datetime.now()
        today = now.date()

        # Filtrer les heures de cette nuit
        tonight_start = datetime.combine(today, time(18, 0))
        tonight_end = datetime.combine(today, time(23, 59))

        tonight = night_quality[
            (night_quality.index >= tonight_start) &
            (night_quality.index <= tonight_end)
        ]

        if tonight.empty:
            return {"status": "no_data"}

        return {
            "status": "available",
            "avg_quality_score": tonight["night_quality_score"].mean(),
            "peak_quality_score": tonight["night_quality_score"].max(),
            "peak_quality_time": tonight["night_quality_score"].idxmax(),
            "clear_hours": (tonight["night_quality_score"] >= 60).sum(),
            "is_observing_recommended": tonight["night_quality_score"].mean() >= 60,
            "avg_cloudcover": tonight["cloudcover"].mean() if "cloudcover" in tonight else None,
            "avg_humidity": tonight["humidity"].mean() if "humidity" in tonight else None,
        }
