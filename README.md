# 🔭 Astro Seeing Forecast

Système de prévision du **seeing astronomique** et des **nuits claires** basé sur les données de modèles météorologiques.

## 📋 Description

Ce projet permet d'accéder aux données de modèles météorologiques (GFS, ECMWF, etc.) via l'API Open-Meteo pour effectuer :

- **Prévisions de seeing** : Qualité de l'image astronomique en arcsec
- **Prévisions de nuits claires** : Analyse de la couverture nuageuse et conditions d'observation
- **Statistiques détaillées** : Meilleures périodes d'observation, scores de qualité

### 🔬 Deux Modèles de Prévision du Seeing

Le projet propose **deux approches** pour calculer le seeing :

1. **Modèle Empirique** (`SeeingForecaster`)
   - Approche simplifiée avec pondérations empiriques
   - Rapide et facile à utiliser
   - Bon pour une première estimation

2. **Modèle Physique CN²** (`PhysicalSeeingForecaster`) ⭐ **RECOMMANDÉ**
   - Basé sur la vraie physique de la turbulence optique
   - Utilise CN² (constante de structure) et le paramètre de Fried (r₀)
   - Plus rigoureux scientifiquement
   - Fournit des informations sur les couches atmosphériques
   - Voir [docs/CN2_MODEL_EXPLAINED.md](docs/CN2_MODEL_EXPLAINED.md) pour les détails

## 🚀 Installation

### Prérequis

- Python 3.8 ou supérieur
- Connexion Internet (pour accéder aux données météo)

### Installation des dépendances

```bash
pip install -r requirements.txt
```

Ou pour une installation en développement :

```bash
pip install -e .
```

## 📖 Utilisation

### 🌡️ Nouveau : Extraction de Température WRF

Le projet inclut maintenant un module pour extraire la température depuis les fichiers de sortie du modèle WRF (Weather Research and Forecasting) :

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Charger un fichier WRF
with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00') as wrf:
    # Extraire la température à une position et un temps donnés
    temperature = wrf.get_temperature_celsius(
        latitude=42.9369,   # Pic du Midi
        longitude=0.1411,
        altitude=2877.0,    # mètres
        datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
    )
    print(f"Température: {temperature:.2f} °C")
```

**Installation des dépendances WRF :**
```bash
pip install -r requirements-wrf.txt
```

**Documentation complète :** Voir [docs/WRF_TEMPERATURE_GUIDE.md](docs/WRF_TEMPERATURE_GUIDE.md)

---

### Exemple basique

```python
from astro_seeing import WeatherDataProvider, SeeingForecaster, ClearNightForecaster

# Configuration du site d'observation
latitude = 42.9369   # Pic du Midi, France
longitude = 0.1411
elevation = 2877     # mètres

# 1. Récupérer les données météo
weather = WeatherDataProvider(latitude, longitude, elevation)
weather_data = weather.get_forecast_data(days=7)

# 2. Calculer le seeing
seeing_forecaster = SeeingForecaster(site_elevation=elevation)
seeing_forecast = seeing_forecaster.calculate_seeing(weather_data)

# Afficher le résumé
summary = seeing_forecaster.generate_summary(seeing_forecast)
print(f"Seeing moyen: {summary['avg_seeing_arcsec']:.2f}\"")
print(f"Meilleur seeing: {summary['best_seeing_arcsec']:.2f}\"")

# 3. Analyser les nuits claires
clear_forecaster = ClearNightForecaster()
night_quality = clear_forecaster.analyze_night_quality(weather_data)

# Prédire le nombre de nuits claires
prediction = clear_forecaster.predict_clear_nights_count(night_quality, days=7)
print(f"Nuits claires prévues: {prediction['clear_nights']}/{prediction['total_nights_analyzed']}")
```

### 🔬 Modèle Physique CN² (Recommandé)

```python
from astro_seeing import WeatherDataProvider, PhysicalSeeingForecaster

# Configuration
weather = WeatherDataProvider(latitude=42.9369, longitude=0.1411, elevation=2877)
weather_data = weather.get_forecast_data(days=7)

# Calculer le seeing avec le modèle physique
physical_forecaster = PhysicalSeeingForecaster(
    site_elevation=2877,
    wavelength=0.5e-6,  # 500 nm (lumière verte)
    telescope_diameter=0.2  # 20 cm
)

seeing_forecast = physical_forecaster.calculate_seeing(weather_data)
summary = physical_forecaster.generate_summary(seeing_forecast)

print(f"Seeing moyen: {summary['avg_seeing_arcsec']:.2f}\"")
print(f"Paramètre de Fried (r₀): {summary['avg_r0_cm']:.1f} cm")
print(f"CN² surface: {summary['avg_cn2_surface']:.2e} m^(-2/3)")
```

### Exemples fournis

Le dossier `examples/` contient plusieurs exemples :

1. **physical_model_example.py** : Modèle physique CN² complet ⭐
   ```bash
   cd examples
   python physical_model_example.py
   ```

2. **compare_models.py** : Comparaison empirique vs physique
   ```bash
   python compare_models.py
   ```

3. **basic_usage.py** : Utilisation modèle empirique
   ```bash
   python basic_usage.py
   ```

4. **custom_location.py** : Analyse comparative de plusieurs sites
   ```bash
   python custom_location.py
   ```

5. **export_data.py** : Exportation des données vers CSV
   ```bash
   python export_data.py
   ```

## 🌟 Fonctionnalités

### Prévision du Seeing

Le seeing est calculé en fonction de :

- **Vent en altitude** : Jet stream et turbulence
- **Gradients de température** : Entre différentes altitudes
- **Humidité** : Impact sur la qualité de l'image
- **Couverture nuageuse** : Obstruction et turbulence

**Échelle de qualité du seeing :**

| Qualité | Valeur (arcsec) | Description |
|---------|----------------|-------------|
| Excellent | < 0.8" | Conditions exceptionnelles |
| Très bon | 0.8" - 1.2" | Excellentes conditions |
| Bon | 1.2" - 1.8" | Bonnes conditions |
| Moyen | 1.8" - 2.5" | Conditions acceptables |
| Médiocre | 2.5" - 3.5" | Conditions difficiles |
| Mauvais | > 3.5" | Observation déconseillée |

### Prévision des Nuits Claires

Analyse basée sur :

- **Couverture nuageuse** (critère principal - 40%)
- **Humidité relative** (25%)
- **Transparence atmosphérique** (20%)
- **Stabilité (vent)** (15%)

**Score de qualité (0-100) :**

- **85-100** : Nuit excellente
- **60-85** : Bonne nuit d'observation
- **40-60** : Conditions partielles
- **< 40** : Observation déconseillée

### Données Météorologiques

Accès à plus de 15 paramètres météorologiques :

- Température (sol et altitude)
- Humidité relative
- Pression atmosphérique
- Vent (vitesse et direction à différentes altitudes)
- Couverture nuageuse
- Point de rosée
- Données astronomiques (lever/coucher soleil/lune)

## 🗂️ Structure du Projet

```
seeing/
├── src/
│   └── astro_seeing/
│       ├── __init__.py              # Package principal
│       ├── weather_data.py          # Accès aux données météo
│       ├── seeing_forecast.py       # Calcul du seeing
│       └── clear_nights.py          # Analyse des nuits claires
├── examples/
│   ├── basic_usage.py               # Exemple complet
│   ├── custom_location.py           # Comparaison de sites
│   └── export_data.py               # Export vers CSV
├── tests/                           # Tests unitaires
├── requirements.txt                 # Dépendances
├── pyproject.toml                   # Configuration du projet
└── README.md                        # Cette documentation
```

## 📊 Interprétation des Résultats

### Seeing

Un seeing de **1.5 arcsec** signifie que les étoiles apparaissent avec un diamètre apparent de 1.5 seconde d'arc. Plus cette valeur est faible, meilleure est la qualité de l'image.

**Recommandations par type d'observation :**

- **Imagerie planétaire haute résolution** : < 1.0"
- **Photométrie d'étoiles** : < 2.0"
- **Imagerie du ciel profond** : < 2.5"
- **Observation visuelle générale** : < 3.0"

### Nuits Claires

Le score de qualité de nuit combine plusieurs facteurs. Une bonne nuit d'observation nécessite :

- Score > 60
- Au moins 3-4 heures consécutives claires
- Couverture nuageuse < 30%
- Humidité < 80%

## 🔧 Personnalisation

### Ajuster les Critères

Vous pouvez personnaliser les seuils selon vos besoins :

```python
# Rechercher uniquement les périodes exceptionnelles
best_times = seeing_forecaster.get_best_observing_times(
    seeing_forecast,
    max_seeing_arcsec=1.0,     # Seeing < 1.0" uniquement
    min_duration_hours=4        # Au moins 4h continues
)

# Critères plus stricts pour les nuits claires
prediction = clear_forecaster.predict_clear_nights_count(
    night_quality,
    min_quality_score=80,       # Score minimum 80/100
    min_clear_hours=6           # 6h claires minimum
)
```

### Changer le Modèle Météo

```python
# Utiliser un modèle spécifique
weather_data = weather.get_forecast_data(
    days=7,
    model="ecmwf_ifs04"  # ECMWF au lieu de best_match
)
```

Modèles disponibles :
- `best_match` (défaut) : Sélection automatique
- `ecmwf_ifs04` : ECMWF IFS
- `gfs_seamless` : GFS NOAA
- Et autres...

## 📈 Exportation des Données

Exportez les prévisions vers CSV pour analyse dans Excel, R, ou autre :

```python
# Combiner toutes les données
import pandas as pd

combined = pd.concat([weather_data, seeing_forecast, night_quality], axis=1)
combined.to_csv("forecast.csv")
```

## 🌍 Sites Célèbres

Quelques coordonnées de sites d'observation réputés :

| Site | Latitude | Longitude | Altitude |
|------|----------|-----------|----------|
| Pic du Midi, France | 42.9369 | 0.1411 | 2877m |
| La Palma, Canaries | 28.7606 | -17.8931 | 2396m |
| Mauna Kea, Hawaii | 19.8207 | -155.4680 | 4205m |
| Cerro Paranal, Chili | -24.6272 | -70.4036 | 2635m |
| La Silla, Chili | -29.2563 | -70.7380 | 2400m |

## ⚠️ Limitations

- Les prévisions sont basées sur des modèles météorologiques qui ont une précision limitée
- Le seeing réel peut varier selon les conditions locales (relief, proximité urbaine, etc.)
- Les données sont limitées à 16 jours maximum
- La formule de calcul du seeing est empirique et peut nécessiter des ajustements selon votre site

## 🤝 Contribution

Les contributions sont bienvenues ! N'hésitez pas à :

- Signaler des bugs
- Proposer des améliorations
- Ajouter des fonctionnalités
- Améliorer la documentation

## 📝 Licence

Ce projet est fourni tel quel pour usage personnel et éducatif.

## 🙏 Remerciements

- **Open-Meteo** pour l'accès gratuit aux données météorologiques
- La communauté astronomique pour les connaissances sur le seeing

## 📞 Support

Pour toute question ou problème, veuillez ouvrir une issue sur le dépôt du projet.

---

**Bon ciel clair ! 🌟**
