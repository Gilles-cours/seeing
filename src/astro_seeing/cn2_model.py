"""
Modèle de calcul de CN² (constante de structure de l'indice de réfraction)
et du seeing basé sur la physique atmosphérique.

Références scientifiques :
- Tatarskii (1961) : Wave Propagation in a Turbulent Medium
- Fried (1966) : Optical Resolution Through a Randomly Inhomogeneous Medium
- Coulman et al. (1988) : Outer scale of turbulence appropriate to modeling
  refractive-index structure profiles
- Vernin & Muñoz-Tuñón (1994) : Measuring astronomical seeing

Le CN² représente l'intensité de la turbulence optique à une altitude donnée.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional


class CN2Calculator:
    """
    Calcule CN² (m^-2/3) à partir des paramètres météorologiques.

    CN² est lié à :
    - Gradient de température vertical (dT/dz)
    - Gradient de potentiel de température (dθ/dz)
    - Vitesse du vent (V)
    - Cisaillement du vent (dV/dz)
    """

    # Constantes physiques
    G = 9.81  # Gravité (m/s²)

    # Altitudes standards pour les calculs (mètres)
    STANDARD_HEIGHTS = [10, 80, 120, 180, 500, 1000, 2000, 5000, 10000]

    def __init__(self, site_elevation: float = 0, wavelength: float = 0.5e-6):
        """
        Initialise le calculateur de CN².

        Args:
            site_elevation: Altitude du site en mètres
            wavelength: Longueur d'onde d'observation en mètres (défaut: 500nm)
        """
        self.site_elevation = site_elevation
        self.wavelength = wavelength  # en mètres
        self.wavenumber = 2 * np.pi / wavelength  # k = 2π/λ

    def calculate_cn2_profile(
        self,
        weather_data: pd.DataFrame,
        use_pressure_levels: bool = True
    ) -> pd.DataFrame:
        """
        Calcule le profil vertical de CN² pour chaque heure.

        Args:
            weather_data: DataFrame avec données météo horaires
            use_pressure_levels: Utiliser les niveaux de pression si disponibles

        Returns:
            DataFrame avec CN² par couche atmosphérique
        """
        result = pd.DataFrame(index=weather_data.index)

        # Calculer CN² pour la couche de surface (0-200m)
        cn2_surface = self._calculate_surface_cn2(weather_data)
        result['cn2_surface'] = cn2_surface

        # Calculer CN² pour la couche frontière (200m-2km)
        cn2_boundary = self._calculate_boundary_layer_cn2(weather_data)
        result['cn2_boundary'] = cn2_boundary

        # Calculer CN² pour la troposphère libre (2-10km)
        cn2_free_atmosphere = self._calculate_free_atmosphere_cn2(weather_data)
        result['cn2_free_atmosphere'] = cn2_free_atmosphere

        # CN² total intégré (moyenné sur toute la colonne)
        result['cn2_integrated'] = self._integrate_cn2_profile(
            cn2_surface, cn2_boundary, cn2_free_atmosphere
        )

        return result

    def _calculate_surface_cn2(self, data: pd.DataFrame) -> pd.Series:
        """
        Calcule CN² dans la couche de surface (0-200m) selon le modèle AFGL.

        Formule empirique de Coulman et al. (1988):
        CN² ≈ A * (dθ/dz)^(-4/3) * V^2

        où:
        - dθ/dz : gradient de température potentielle
        - V : vitesse du vent
        - A : constante empirique
        """
        cn2_surface = pd.Series(0.0, index=data.index)

        # Récupérer les données nécessaires
        if "temperature_2m" not in data.columns or "windspeed_10m" not in data.columns:
            return cn2_surface

        temp_2m = data["temperature_2m"].fillna(15)  # °C
        temp_80m = data.get("temperature_80m", temp_2m - 0.65)  # Gradient adiabatique ~0.65°C/100m
        temp_120m = data.get("temperature_120m", temp_2m - 1.0)

        wind_10m = data["windspeed_10m"].fillna(5)  # km/h
        wind_80m = data.get("windspeed_80m", wind_10m * 1.5)

        # Convertir en unités SI
        wind_10m_ms = wind_10m / 3.6  # m/s
        wind_80m_ms = wind_80m / 3.6  # m/s

        # Calculer le gradient de température (K/m)
        dz = 78  # différence d'altitude 80m - 2m
        dT_dz = (temp_80m - temp_2m) / dz

        # Température moyenne (en Kelvin)
        T_avg = (temp_2m + temp_80m) / 2 + 273.15

        # Gradient de température potentielle (K/m)
        # θ = T * (P0/P)^(R/cp), donc dθ/dz ≈ dT/dz + Γ
        # où Γ = g/cp ≈ 0.0098 K/m (taux adiabatique)
        gamma_adiabatic = self.G / 1004  # cp de l'air ≈ 1004 J/(kg·K)
        dtheta_dz = dT_dz + gamma_adiabatic

        # Éviter les gradients nuls ou négatifs (inversion)
        # Utiliser une valeur absolue minimale pour la stabilité
        dtheta_dz_abs = np.abs(dtheta_dz)
        dtheta_dz_abs = np.maximum(dtheta_dz_abs, 1e-4)  # minimum 0.0001 K/m

        # Vitesse moyenne du vent
        V_avg = (wind_10m_ms + wind_80m_ms) / 2

        # Formule de Tatarskii-Coulman pour CN²
        # CN² ≈ A * M² où M = (dθ/dz)^(-1/2) * V
        # A est un coefficient empirique ~ 2.8e-3 pour la couche de surface
        A = 2.8e-3

        # Calcul de CN² (m^-2/3)
        cn2_surface = A * (dtheta_dz_abs ** (-4/3)) * (V_avg ** 2)

        # Limiter les valeurs extrêmes
        cn2_surface = np.clip(cn2_surface, 1e-18, 1e-11)

        return cn2_surface

    def _calculate_boundary_layer_cn2(self, data: pd.DataFrame) -> pd.Series:
        """
        Calcule CN² dans la couche limite atmosphérique (200m-2km).

        Dans cette couche, CN² décroît typiquement comme h^(-4/3).
        """
        cn2_boundary = pd.Series(0.0, index=data.index)

        if "temperature_120m" not in data.columns:
            # Estimer à partir de la surface avec décroissance exponentielle
            cn2_surface = self._calculate_surface_cn2(data)
            cn2_boundary = cn2_surface * 0.3  # ~30% de la valeur de surface
            return cn2_boundary

        temp_120m = data["temperature_120m"].fillna(15)
        temp_180m = data.get("temperature_180m", temp_120m - 0.4)

        wind_120m = data.get("windspeed_120m", data.get("windspeed_10m", 10) * 1.8)
        wind_180m = data.get("windspeed_180m", wind_120m * 1.1)

        # Gradient de température
        dz = 60  # 180m - 120m
        dT_dz = (temp_180m - temp_120m) / dz

        # Température moyenne
        T_avg = (temp_120m + temp_180m) / 2 + 273.15

        # Gradient de température potentielle
        gamma_adiabatic = self.G / 1004
        dtheta_dz = np.abs(dT_dz + gamma_adiabatic)
        dtheta_dz = np.maximum(dtheta_dz, 1e-4)

        # Vitesse moyenne
        V_avg = ((wind_120m + wind_180m) / 2) / 3.6  # m/s

        # Coefficient plus faible que la surface (moins de turbulence)
        A = 1.5e-3

        cn2_boundary = A * (dtheta_dz ** (-4/3)) * (V_avg ** 2)
        cn2_boundary = np.clip(cn2_boundary, 1e-19, 1e-12)

        return cn2_boundary

    def _calculate_free_atmosphere_cn2(self, data: pd.DataFrame) -> pd.Series:
        """
        Calcule CN² dans la troposphère libre (2-10km).

        Cette contribution vient principalement du jet stream.
        Utilise le modèle Hufnagel-Valley si pas de données directes.
        """
        cn2_free = pd.Series(0.0, index=data.index)

        # Vérifier si on a des données de vent en altitude
        # (idéalement on voudrait 500 hPa, 300 hPa, 200 hPa)

        # Estimer le vent du jet stream
        # Si on a le vent à 180m, extrapoler
        if "windspeed_180m" in data.columns:
            wind_180m = data["windspeed_180m"].fillna(20)
            # Le jet stream est typiquement 3-5x plus fort que le vent à 180m
            jet_stream_estimate = wind_180m * 4 / 3.6  # m/s
        else:
            # Utiliser une valeur typique
            jet_stream_estimate = 30.0  # m/s (environ 108 km/h)

        # Modèle Hufnagel-Valley simplifié pour la haute atmosphère
        # CN²(h) = 2.7e-16 * V_rms² pour h ~ 5-10 km
        # où V_rms est la vitesse RMS du vent en altitude

        V_rms = jet_stream_estimate
        cn2_free = 2.7e-16 * (V_rms ** 2)

        # Limiter les valeurs
        cn2_free = np.clip(cn2_free, 1e-20, 1e-13)

        return cn2_free

    def _integrate_cn2_profile(
        self,
        cn2_surface: pd.Series,
        cn2_boundary: pd.Series,
        cn2_free: pd.Series
    ) -> pd.Series:
        """
        Intègre le profil CN² sur toute la colonne atmosphérique.

        L'intégrale ∫ CN²(h) dh est nécessaire pour calculer r₀.

        On utilise une somme pondérée par l'épaisseur des couches:
        - Surface (0-200m): épaisseur 200m
        - Boundary layer (200m-2km): épaisseur 1800m
        - Free atmosphere (2-10km): épaisseur 8000m
        """
        # Épaisseurs des couches (mètres)
        h_surface = 200
        h_boundary = 1800
        h_free = 8000

        # Intégrale = somme des CN² * épaisseur
        integrated = (
            cn2_surface * h_surface +
            cn2_boundary * h_boundary +
            cn2_free * h_free
        )

        return integrated

    def calculate_fried_parameter(self, cn2_integrated: pd.Series) -> pd.Series:
        """
        Calcule le paramètre de Fried r₀ à partir de CN² intégré.

        Formule de Fried (1966):
        r₀ = [0.423 * k² * sec(z) * ∫ CN²(h) dh]^(-3/5)

        où:
        - k = 2π/λ (nombre d'onde)
        - sec(z) = 1/cos(z) (masse d'air, z = angle zénithal)
        - Pour z=0 (zénith), sec(z) = 1

        Args:
            cn2_integrated: Intégrale de CN² sur la colonne (m^-2/3 * m = m^1/3)

        Returns:
            r₀ en mètres
        """
        # Supposer observation au zénith (sec(z) = 1)
        sec_z = 1.0

        # Formule de Fried
        r0 = (0.423 * (self.wavenumber ** 2) * sec_z * cn2_integrated) ** (-3/5)

        # Limiter les valeurs (typiquement 5-30 cm)
        r0 = np.clip(r0, 0.02, 0.50)  # 2cm à 50cm

        return r0

    def fried_to_seeing(self, r0: pd.Series, fwhm_factor: float = 0.98) -> pd.Series:
        """
        Convertit le paramètre de Fried en seeing FWHM (Full Width Half Maximum).

        Formule:
        FWHM ≈ 0.98 * λ/r₀ (en radians)

        Le facteur 0.98 vient de la théorie de Kolmogorov pour une turbulence pleinement
        développée. Il peut varier légèrement (0.98-1.03) selon les hypothèses.

        Args:
            r0: Paramètre de Fried en mètres
            fwhm_factor: Facteur de conversion (défaut: 0.98)

        Returns:
            Seeing en secondes d'arc
        """
        # FWHM en radians
        fwhm_rad = fwhm_factor * self.wavelength / r0

        # Convertir en secondes d'arc (1 radian = 206265 arcsec)
        fwhm_arcsec = fwhm_rad * 206265

        # Limiter les valeurs (typiquement 0.3" à 5")
        fwhm_arcsec = np.clip(fwhm_arcsec, 0.3, 6.0)

        return fwhm_arcsec


class PhysicalSeeingForecaster:
    """
    Calculateur de seeing basé sur le modèle physique CN².

    Cette approche est plus rigoureuse que le modèle empirique car elle utilise
    la vraie physique de la turbulence optique atmosphérique.
    """

    def __init__(
        self,
        site_elevation: float = 0,
        wavelength: float = 0.5e-6,
        telescope_diameter: float = 0.2
    ):
        """
        Initialise le calculateur de seeing physique.

        Args:
            site_elevation: Altitude du site en mètres
            wavelength: Longueur d'onde d'observation (défaut: 500nm = lumière verte)
            telescope_diameter: Diamètre du télescope en mètres (pour calculs avancés)
        """
        self.site_elevation = site_elevation
        self.wavelength = wavelength
        self.telescope_diameter = telescope_diameter
        self.cn2_calculator = CN2Calculator(site_elevation, wavelength)

    def calculate_seeing(self, weather_data: pd.DataFrame) -> pd.DataFrame:
        """
        Calcule le seeing basé sur le modèle physique CN².

        Args:
            weather_data: DataFrame avec données météo horaires

        Returns:
            DataFrame avec seeing et paramètres physiques
        """
        result = pd.DataFrame(index=weather_data.index)

        # 1. Calculer le profil CN²
        cn2_profile = self.cn2_calculator.calculate_cn2_profile(weather_data)

        # 2. Calculer le paramètre de Fried r₀
        r0 = self.cn2_calculator.calculate_fried_parameter(
            cn2_profile['cn2_integrated']
        )

        # 3. Convertir en seeing FWHM
        seeing_arcsec = self.cn2_calculator.fried_to_seeing(r0)

        # Stocker les résultats
        result['seeing_arcsec'] = seeing_arcsec
        result['r0_cm'] = r0 * 100  # Convertir en cm pour lisibilité
        result['cn2_surface'] = cn2_profile['cn2_surface']
        result['cn2_boundary'] = cn2_profile['cn2_boundary']
        result['cn2_free_atmosphere'] = cn2_profile['cn2_free_atmosphere']
        result['cn2_integrated'] = cn2_profile['cn2_integrated']

        # Ajouter la classification de qualité
        from .seeing_forecast import SeeingQuality
        result['seeing_quality'] = seeing_arcsec.apply(
            lambda x: SeeingQuality.from_value(x).name
        )

        # Score de qualité (0-100)
        result['quality_score'] = 100 * np.exp(-seeing_arcsec / 1.5)
        result['quality_score'] = np.clip(result['quality_score'], 0, 100)

        return result

    def generate_summary(self, seeing_forecast: pd.DataFrame) -> Dict:
        """
        Génère un résumé des prévisions de seeing.

        Args:
            seeing_forecast: DataFrame avec les prévisions

        Returns:
            Dictionnaire avec statistiques
        """
        return {
            "avg_seeing_arcsec": seeing_forecast["seeing_arcsec"].mean(),
            "best_seeing_arcsec": seeing_forecast["seeing_arcsec"].min(),
            "worst_seeing_arcsec": seeing_forecast["seeing_arcsec"].max(),
            "median_seeing_arcsec": seeing_forecast["seeing_arcsec"].median(),
            "avg_r0_cm": seeing_forecast["r0_cm"].mean(),
            "best_r0_cm": seeing_forecast["r0_cm"].max(),
            "avg_cn2_surface": seeing_forecast["cn2_surface"].mean(),
            "avg_quality_score": seeing_forecast["quality_score"].mean(),
            "hours_excellent": (seeing_forecast["seeing_quality"] == "EXCELLENT").sum(),
            "hours_very_good": (seeing_forecast["seeing_quality"] == "VERY_GOOD").sum(),
            "hours_good": (seeing_forecast["seeing_quality"] == "GOOD").sum(),
            "hours_usable": (seeing_forecast["seeing_arcsec"] <= 2.5).sum(),
            "best_time": seeing_forecast["seeing_arcsec"].idxmin(),
            "best_time_value": seeing_forecast["seeing_arcsec"].min(),
        }
