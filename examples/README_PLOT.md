# 📈 Tracer des Profils Verticaux de Température WRF

## 🚀 Utilisation rapide

### Pour Brunissard (21 décembre 2025, minuit UTC)

```bash
cd /home/user/seeing/examples
python plot_temperature_altitude.py
```

### Pour un site personnalisé

```python
from datetime import datetime
from plot_temperature_altitude import plot_temperature_profile

# Tracer le profil
altitudes, temperatures = plot_temperature_profile(
    wrf_file='wrfout_d01_2025-12-21_00:00:00',
    latitude=44.85,      # Latitude en degrés
    longitude=6.62,      # Longitude en degrés
    datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
    site_name='Mon Site',
    site_altitude=1700,  # mètres
    output_file='profil.png'
)
```

## 📋 Prérequis

```bash
# Installer les dépendances
pip install -r requirements-wrf.txt
```

Ou manuellement :
```bash
pip install wrf-python netCDF4 matplotlib numpy
```

## 🌡️ Brunissard

**Fonction dédiée :**
```python
from plot_temperature_altitude import plot_brunissard_2025_12_21

plot_brunissard_2025_12_21()
```

**Informations :**
- 📍 Localisation : Hautes-Alpes, France
- 🗺️ Coordonnées : 44.8517°N, 6.6175°E
- ⛰️ Altitude : 1700 m
- 📅 Date : 21 décembre 2025 à 00:00 UTC

**Fichier WRF requis :**
```
wrfout_d01_2025-12-21_00:00:00
```

## 📊 Ce que produit le script

1. **Graphique affiché** : Profil température-altitude
2. **Fichier PNG** : `brunissard_temperature_profile_2025-12-21.png` (300 DPI)
3. **Statistiques console** :
   - Température au sol
   - Température en altitude
   - Température au site (1700 m)
   - Gradient thermique (°C/km)
   - Altitude du niveau 0°C
   - Tableau du profil

## 📖 Documentation complète

Voir le guide détaillé : [`docs/PLOT_TEMPERATURE_GUIDE.md`](../docs/PLOT_TEMPERATURE_GUIDE.md)

## ⚠️ Note importante

**Vous devez avoir un fichier WRF valide** pour que le script fonctionne. Si vous n'avez pas de fichier WRF pour le 21 décembre 2025, le script affichera un message d'erreur avec des instructions.

---

**Bon tracés ! 📈**
