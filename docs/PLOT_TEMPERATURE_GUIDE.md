# 📈 Guide : Tracer les Profils Verticaux de Température WRF

Ce guide explique comment utiliser la fonction `plot_temperature_profile` pour tracer des profils verticaux de température depuis les fichiers WRF.

---

## 📋 Table des matières

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Utilisation rapide](#utilisation-rapide)
4. [Exemple : Brunissard](#exemple-brunissard)
5. [Personnalisation](#personnalisation)
6. [Interprétation](#interprétation)

---

## Introduction

La fonction `plot_temperature_profile()` permet de :

- ✅ Extraire un profil vertical complet de température depuis WRF
- ✅ Créer un graphique professionnel température vs altitude
- ✅ Marquer l'altitude et la température d'un site spécifique
- ✅ Sauvegarder le graphique en haute résolution (300 DPI)
- ✅ Afficher des statistiques du profil

---

## Installation

### Prérequis

```bash
# Installer toutes les dépendances WRF (incluant matplotlib)
pip install -r requirements-wrf.txt
```

Ou manuellement :

```bash
pip install wrf-python netCDF4 numpy matplotlib
```

### Vérifier l'installation

```python
import matplotlib.pyplot as plt
from astro_seeing import WRFTemperatureProvider
print("✓ Tout est installé correctement")
```

---

## Utilisation rapide

### Exemple minimal

```python
from datetime import datetime
from plot_temperature_altitude import plot_temperature_profile

# Tracer le profil de température
altitudes, temperatures = plot_temperature_profile(
    wrf_file='wrfout_d01_2025-12-21_00:00:00',
    latitude=44.85,
    longitude=6.62,
    datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
    site_name='Mon Site',
    site_altitude=1700
)
```

### Paramètres de la fonction

```python
def plot_temperature_profile(
    wrf_file: str,              # Chemin vers le fichier WRF
    latitude: float,            # Latitude en degrés décimaux
    longitude: float,           # Longitude en degrés décimaux
    datetime_obj: datetime,     # Date et heure UTC
    max_altitude: float = 20000,  # Altitude max en mètres (défaut: 20 km)
    site_name: str = "Site",    # Nom du site pour le titre
    site_altitude: float = None,  # Altitude du site (pour marqueur)
    output_file: str = None,    # Nom du fichier de sortie PNG
    show_plot: bool = True      # Afficher le graphique
) -> Tuple[np.ndarray, np.ndarray]:  # Retourne (altitudes, températures)
```

---

## Exemple : Brunissard

### Fonction dédiée

Le module inclut une fonction spécifique pour Brunissard le 21 décembre 2025 à minuit UTC :

```python
from plot_temperature_altitude import plot_brunissard_2025_12_21

# Exécuter directement
plot_brunissard_2025_12_21()
```

### Informations sur Brunissard

- **Localisation** : Hautes-Alpes, France
- **Coordonnées** : 44.8517°N, 6.6175°E
- **Altitude** : 1700 m
- **Date** : 21 décembre 2025 à 00:00 UTC (solstice d'hiver)

### Fichier WRF requis

La fonction cherche le fichier :
```
wrfout_d01_2025-12-21_00:00:00
```

### Sortie attendue

Le script génère :

1. **Graphique affiché** : Profil température-altitude
2. **Fichier PNG sauvegardé** : `brunissard_temperature_profile_2025-12-21.png` (300 DPI)
3. **Statistiques console** :
   - Température au sol
   - Température en altitude
   - Température au site (1700 m)
   - Gradient thermique (°C/km)
   - Altitude du niveau 0°C
   - Tableau du profil tous les 2 km

### Exemple de sortie console

```
======================================================================
EXTRACTION DU PROFIL VERTICAL DE TEMPÉRATURE
======================================================================
Site           : Brunissard
Coordonnées    : 44.8517°N, 6.6175°E
Altitude site  : 1700 m
Date/Heure UTC : 2025-12-21 00:00:00
Altitude max   : 20000 m
Fichier WRF    : wrfout_d01_2025-12-21_00:00:00
======================================================================

✓ Profil extrait : 45 niveaux verticaux
  Altitude min   : 650 m
  Altitude max   : 19840 m
  Temp. au sol   : -2.3 °C
  Temp. en alt.  : -58.7 °C
  Temp. à 1700m  : -4.1 °C

📊 STATISTIQUES DU PROFIL
======================================================================
Température minimale : -58.7 °C à 19840 m
Température maximale : -2.3 °C à 650 m
Gradient thermique   : -6.52 °C/km
Altitude 0°C         : 950 m
======================================================================

📋 ÉCHANTILLON DU PROFIL (tous les 2 km)
  Altitude (m) | Température (°C)
------------------------------------
              0 |             -2.3
           2000 |             -7.5
           4000 |            -15.2
           6000 |            -23.1
           8000 |            -31.8
          10000 |            -40.2
          12000 |            -47.9
          14000 |            -52.4
          16000 |            -55.3
          18000 |            -57.8
          20000 |            -58.7
```

---

## Personnalisation

### Changer l'altitude maximale

```python
# Profil jusqu'à 15 km seulement
altitudes, temps = plot_temperature_profile(
    wrf_file='wrfout_d01_2025-12-21_00:00:00',
    latitude=44.85,
    longitude=6.62,
    datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
    max_altitude=15000,  # 15 km au lieu de 20 km
    site_name='Brunissard'
)
```

### Sauvegarder sans afficher

```python
# Sauvegarder le graphique sans l'afficher
altitudes, temps = plot_temperature_profile(
    wrf_file='wrfout_d01_2025-12-21_00:00:00',
    latitude=44.85,
    longitude=6.62,
    datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
    output_file='mon_profil.png',
    show_plot=False  # Ne pas afficher
)
```

### Analyser plusieurs sites

```python
from datetime import datetime
from plot_temperature_altitude import plot_temperature_profile

# Liste de sites
sites = {
    'Brunissard': (44.8517, 6.6175, 1700),
    'Pic du Midi': (42.9369, 0.1411, 2877),
    'La Palma': (28.7606, -17.8931, 2396),
}

target_date = datetime(2025, 12, 21, 0, 0, 0)
wrf_file = 'wrfout_d01_2025-12-21_00:00:00'

for site_name, (lat, lon, alt) in sites.items():
    print(f"\n--- {site_name} ---")
    plot_temperature_profile(
        wrf_file=wrf_file,
        latitude=lat,
        longitude=lon,
        datetime_obj=target_date,
        site_name=site_name,
        site_altitude=alt,
        output_file=f'{site_name.lower()}_profile.png',
        show_plot=False  # Sauvegarder seulement
    )

print("\n✓ Tous les profils ont été générés")
```

### Comparer plusieurs dates

```python
from datetime import datetime, timedelta
from plot_temperature_altitude import plot_temperature_profile

# Brunissard à différentes heures
lat, lon, alt = 44.8517, 6.6175, 1700
base_date = datetime(2025, 12, 21, 0, 0, 0)

for hour in [0, 6, 12, 18]:
    target_time = base_date + timedelta(hours=hour)

    plot_temperature_profile(
        wrf_file=f'wrfout_d01_2025-12-21_{hour:02d}:00:00',
        latitude=lat,
        longitude=lon,
        datetime_obj=target_time,
        site_name=f'Brunissard {hour:02d}h UTC',
        site_altitude=alt,
        output_file=f'brunissard_{hour:02d}h.png',
        show_plot=False
    )
```

### Calculer des statistiques supplémentaires

```python
from datetime import datetime
from plot_temperature_altitude import plot_temperature_profile
import numpy as np

# Extraire le profil
altitudes, temps = plot_temperature_profile(
    wrf_file='wrfout_d01_2025-12-21_00:00:00',
    latitude=44.85,
    longitude=6.62,
    datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
    show_plot=False  # Juste pour l'analyse
)

# Calculer des statistiques personnalisées
print("\n📊 STATISTIQUES PERSONNALISÉES")
print("="*50)

# Gradient thermique par couche
for i in range(len(altitudes) - 1):
    if i % 10 == 0:  # Tous les 10 niveaux
        dz = altitudes[i+1] - altitudes[i]
        dt = temps[i+1] - temps[i]
        gradient = (dt / dz) * 1000  # °C/km
        print(f"Gradient {altitudes[i]:.0f}-{altitudes[i+1]:.0f}m : {gradient:.2f} °C/km")

# Température moyenne par tranche d'altitude
for alt_min in range(0, 10000, 2000):
    alt_max = alt_min + 2000
    mask = (altitudes >= alt_min) & (altitudes < alt_max)
    if mask.any():
        temp_moy = np.mean(temps[mask])
        print(f"Temp. moyenne {alt_min}-{alt_max}m : {temp_moy:.1f} °C")
```

---

## Interprétation

### Gradient thermique standard

En conditions atmosphériques standard :
- **Troposphère** (0-11 km) : Environ **-6.5 °C/km**
- **Tropopause** (11-20 km) : Température stable ou légèrement croissante
- **Stratosphère** (>20 km) : Température croissante

### Inversions thermiques

Si la température **augmente** avec l'altitude (gradient positif), c'est une **inversion thermique** :
- ❄️ Commune en hiver, la nuit, en vallée
- 🌫️ Favorise le brouillard et la pollution
- 🔭 Excellent pour le seeing astronomique (air stable)

### Altitude 0°C

- Important pour prévisions de neige
- Généralement entre 1000-3000m en hiver dans les Alpes
- Variable selon la saison et les conditions

### Applications astronomiques

Pour le **seeing astronomique** :

1. **Gradient faible** (< 4 °C/km) → Bon seeing ⭐⭐⭐
2. **Gradient moyen** (4-7 °C/km) → Seeing moyen ⭐⭐
3. **Gradient fort** (> 7 °C/km) → Mauvais seeing ⭐

---

## Exemples de graphiques

### Graphique type produit

Le graphique généré contient :

```
┌─────────────────────────────────────────┐
│  Profil Vertical de Température        │
│  Brunissard (1700 m)                    │
│  21 décembre 2025 à 00:00 UTC           │
│                                         │
│ 20 ┤                                    │
│    │         ╱                          │
│ 15 ┤        ╱                           │
│    │       ╱                            │
│ 10 ┤      ╱                             │
│    │     ╱                              │
│  5 ┤    ╱                               │
│    │   ╱  ← Profil WRF                 │
│  0 ┤__╱___●_____ Altitude Brunissard   │
│    │      ↑                             │
│    │  T = -4.1°C                        │
│    └─────────────────────────────────── │
│    -60  -40  -20   0                   │
│         Température (°C)               │
└─────────────────────────────────────────┘
```

Éléments du graphique :
- 📈 **Courbe bleue** : Profil de température WRF
- 🔴 **Point rouge** : Température au site
- ➖ **Ligne horizontale rouge** : Altitude du site
- ⋮ **Ligne verticale grise** : 0°C de référence
- 📏 **Grille** : Repères visuels

---

## Exécution depuis la ligne de commande

### Méthode 1 : Script complet

```bash
cd /home/user/seeing/examples
python plot_temperature_altitude.py
```

Cela exécute la fonction `plot_brunissard_2025_12_21()` automatiquement.

### Méthode 2 : Import dans Python

```bash
python
```

```python
>>> from plot_temperature_altitude import plot_brunissard_2025_12_21
>>> plot_brunissard_2025_12_21()
```

### Méthode 3 : Fonction générique

```bash
python
```

```python
>>> from datetime import datetime
>>> from plot_temperature_altitude import plot_temperature_profile
>>>
>>> plot_temperature_profile(
...     wrf_file='wrfout_d01_2025-12-21_00:00:00',
...     latitude=44.85,
...     longitude=6.62,
...     datetime_obj=datetime(2025, 12, 21, 0, 0, 0),
...     site_name='Brunissard',
...     site_altitude=1700
... )
```

---

## Dépannage

### Erreur : Fichier WRF non trouvé

```
FileNotFoundError: Fichier WRF non trouvé: wrfout_d01_2025-12-21_00:00:00
```

**Solution :**
1. Vérifiez que le fichier WRF existe
2. Utilisez le chemin absolu : `/path/to/wrfout_d01_2025-12-21_00:00:00`
3. Modifiez le nom du fichier dans le script

### Erreur : Module matplotlib non trouvé

```
ImportError: No module named 'matplotlib'
```

**Solution :**
```bash
pip install matplotlib
# ou
pip install -r requirements-wrf.txt
```

### Erreur : Backend wrf-python

```
ImportError: wrf-python n'est pas installé
```

**Solution :**
```bash
pip install wrf-python netCDF4
```

### Le graphique ne s'affiche pas

Si vous êtes sur un serveur sans interface graphique :

```python
# Sauvegarder sans afficher
plot_temperature_profile(
    ...,
    show_plot=False,  # ← Désactiver l'affichage
    output_file='profil.png'  # ← Juste sauvegarder
)
```

---

## 📚 Ressources

- **Module principal** : `src/astro_seeing/wrf_temperature.py`
- **Guide WRF** : `docs/WRF_TEMPERATURE_GUIDE.md`
- **Exemples WRF** : `examples/wrf_temperature_example.py`
- **Tests** : `tests/test_wrf_temperature.py`

---

## 📞 Support

Pour toute question :
1. Consultez le guide WRF complet : `WRF_TEMPERATURE_GUIDE.md`
2. Voir les exemples dans `/examples/`
3. Ouvrir une issue sur le dépôt

---

**Bon tracés ! 📈🌡️**
