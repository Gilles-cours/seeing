# 🌡️ Guide d'utilisation du WRF Temperature Provider

Ce guide explique comment utiliser la classe `WRFTemperatureProvider` pour extraire la température depuis les fichiers de sortie du modèle WRF (Weather Research and Forecasting).

## 📋 Table des matières

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Concepts de base](#concepts-de-base)
4. [Utilisation](#utilisation)
5. [Exemples](#exemples)
6. [Backends disponibles](#backends-disponibles)
7. [FAQ](#faq)

---

## Introduction

Le module `wrf_temperature` permet d'extraire la température atmosphérique depuis les fichiers NetCDF produits par le modèle WRF. Il propose deux backends :

- **wrf-python** (recommandé) : Bibliothèque officielle NCAR avec fonctions spécialisées WRF
- **xarray** : Alternative plus légère pour lecture simple

### Fonctionnalités principales

- ✅ Extraction de température à une position (lat, lon, altitude) et un temps donnés
- ✅ Profils verticaux de température
- ✅ Séries temporelles
- ✅ Support de plusieurs formats de temps (datetime ou index)
- ✅ Température en Kelvin ou Celsius
- ✅ Context manager pour gestion automatique des ressources

---

## Installation

### Option 1 : wrf-python (Recommandée)

```bash
pip install wrf-python netCDF4 numpy
```

Ou utilisez le fichier de requirements fourni :

```bash
pip install -r requirements-wrf.txt
```

### Option 2 : xarray (Alternative)

```bash
pip install xarray netCDF4 numpy
```

### Vérifier l'installation

```python
# Test wrf-python
try:
    import wrf
    import netCDF4
    print("✓ wrf-python installé avec succès")
except ImportError:
    print("✗ wrf-python non installé")

# Test xarray
try:
    import xarray
    print("✓ xarray installé avec succès")
except ImportError:
    print("✗ xarray non installé")
```

---

## Concepts de base

### Fichiers WRF

Les fichiers WRF ont généralement le format :
```
wrfout_d<domain>_<date>_<time>
```

Exemples :
- `wrfout_d01_2024-01-01_00:00:00`
- `wrfout_d02_2024-01-15_12:00:00`

### Coordonnées

- **Latitude** : Degrés décimaux (-90 à +90)
- **Longitude** : Degrés décimaux (-180 à +180)
- **Altitude** : Mètres au-dessus du niveau de la mer

### Temps

Deux façons de spécifier le temps :

1. **datetime** : Objet `datetime.datetime`
   ```python
   from datetime import datetime
   dt = datetime(2024, 1, 1, 12, 0, 0)
   ```

2. **time_index** : Index entier (0, 1, 2, ...)
   ```python
   time_index = 0  # Premier pas de temps
   ```

---

## Utilisation

### Utilisation basique

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Créer le provider
provider = WRFTemperatureProvider(
    wrf_file_path='wrfout_d01_2024-01-01_00:00:00',
    backend='wrf-python'
)

# Extraire la température
temperature_kelvin = provider.get_temperature(
    latitude=42.9369,   # Pic du Midi
    longitude=0.1411,
    altitude=2877.0,    # 2877 mètres
    datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
)

print(f"Température: {temperature_kelvin:.2f} K")

# Fermer le fichier
provider.close()
```

### Avec context manager (recommandé)

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Le fichier est fermé automatiquement
with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00') as provider:
    temp_celsius = provider.get_temperature_celsius(
        latitude=42.9369,
        longitude=0.1411,
        altitude=2877.0,
        datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
    )
    print(f"Température: {temp_celsius:.2f} °C")
```

### Fonction utilitaire rapide

```python
from datetime import datetime
from astro_seeing import get_wrf_temperature

# Usage en une ligne
temp = get_wrf_temperature(
    wrf_file='wrfout_d01_2024-01-01_00:00:00',
    latitude=42.9369,
    longitude=0.1411,
    altitude=2877.0,
    datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
)
```

---

## Exemples

### Exemple 1 : Température à un point

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Observatoire du Pic du Midi
LAT = 42.9369
LON = 0.1411
ALT = 2877.0

with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00') as wrf:
    temp = wrf.get_temperature_celsius(
        latitude=LAT,
        longitude=LON,
        altitude=ALT,
        datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
    )
    print(f"Température au Pic du Midi: {temp:.1f} °C")
```

**Sortie :**
```
Température au Pic du Midi: -5.3 °C
```

### Exemple 2 : Profil vertical

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider
import matplotlib.pyplot as plt

with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00') as wrf:
    # Extraire profil jusqu'à 15 km
    altitudes, temperatures = wrf.get_temperature_profile(
        latitude=42.9369,
        longitude=0.1411,
        datetime_obj=datetime(2024, 1, 1, 12, 0, 0),
        max_altitude=15000
    )

    # Convertir en Celsius
    temps_celsius = temperatures - 273.15

    # Tracer le profil
    plt.figure(figsize=(8, 10))
    plt.plot(temps_celsius, altitudes / 1000, linewidth=2)
    plt.xlabel('Température (°C)', fontsize=12)
    plt.ylabel('Altitude (km)', fontsize=12)
    plt.title('Profil vertical de température', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('profil_temperature.png', dpi=150)
    print("✓ Profil sauvegardé dans profil_temperature.png")
```

### Exemple 3 : Série temporelle

```python
from datetime import datetime, timedelta
from astro_seeing import WRFTemperatureProvider
import pandas as pd

LAT, LON, ALT = 42.9369, 0.1411, 2877.0
start_time = datetime(2024, 1, 1, 0, 0, 0)

temps_list = []
temperatures = []

with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00') as wrf:
    # Extraire température toutes les heures pendant 24h
    for hour in range(24):
        current_time = start_time + timedelta(hours=hour)
        temp = wrf.get_temperature_celsius(
            latitude=LAT,
            longitude=LON,
            altitude=ALT,
            datetime_obj=current_time
        )
        temps_list.append(current_time)
        temperatures.append(temp)

# Créer DataFrame
df = pd.DataFrame({
    'Date': temps_list,
    'Température (°C)': temperatures
})

print(df)
df.to_csv('temperature_series.csv', index=False)
```

### Exemple 4 : Comparaison multi-sites

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Plusieurs observatoires
sites = {
    'Pic du Midi': (42.9369, 0.1411, 2877),
    'La Palma': (28.7606, -17.8931, 2396),
    'Cerro Paranal': (-24.6272, -70.4036, 2635),
}

target_time = datetime(2024, 1, 1, 12, 0, 0)

with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00') as wrf:
    print(f"Températures le {target_time}\n")
    print(f"{'Site':<20} {'Latitude':>10} {'Longitude':>10} {'Alt (m)':>8} {'Temp (°C)':>10}")
    print("-" * 70)

    for site_name, (lat, lon, alt) in sites.items():
        temp = wrf.get_temperature_celsius(
            latitude=lat,
            longitude=lon,
            altitude=alt,
            datetime_obj=target_time
        )
        print(f"{site_name:<20} {lat:>10.4f} {lon:>10.4f} {alt:>8.0f} {temp:>10.1f}")
```

### Exemple 5 : Utilisation avec xarray

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Utiliser xarray comme backend alternatif
with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00', backend='xarray') as wrf:
    temp = wrf.get_temperature_celsius(
        latitude=42.9369,
        longitude=0.1411,
        altitude=2877.0,
        datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
    )
    print(f"Température (xarray): {temp:.2f} °C")
```

---

## Backends disponibles

### wrf-python (Recommandé)

**Avantages :**
- ✅ Bibliothèque officielle NCAR
- ✅ Fonctions de diagnostic spécialisées WRF
- ✅ Meilleure précision pour interpolations
- ✅ Support complet des variables WRF

**Inconvénients :**
- ⚠️ Installation plus lourde
- ⚠️ Dépendances supplémentaires

**Installation :**
```bash
pip install wrf-python netCDF4
```

### xarray

**Avantages :**
- ✅ Plus léger
- ✅ Bon pour lecture simple
- ✅ Large écosystème Python scientifique

**Inconvénients :**
- ⚠️ Moins de fonctions WRF spécialisées
- ⚠️ Calculs manuels nécessaires

**Installation :**
```bash
pip install xarray netCDF4
```

### Comparaison

| Critère | wrf-python | xarray |
|---------|------------|--------|
| Précision | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Facilité | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Rapidité | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Fonctionnalités | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |

---

## FAQ

### Q1 : Quelle est la différence entre Kelvin et Celsius ?

```python
# Conversion
temp_celsius = temp_kelvin - 273.15
temp_kelvin = temp_celsius + 273.15
```

Le module fournit les deux :
- `get_temperature()` → Kelvin
- `get_temperature_celsius()` → Celsius

### Q2 : Comment trouver les temps disponibles dans mon fichier ?

```python
import netCDF4

ncfile = netCDF4.Dataset('wrfout_d01_2024-01-01_00:00:00')
times = ncfile.variables['Times'][:]
print(f"Nombre de pas de temps: {len(times)}")
print(f"Premier temps: {times[0]}")
print(f"Dernier temps: {times[-1]}")
ncfile.close()
```

### Q3 : Que faire si mon fichier WRF est très volumineux ?

Utilisez `time_index` au lieu de `datetime_obj` pour éviter de parser tous les temps :

```python
# Plus rapide pour fichiers volumineux
temp = provider.get_temperature(
    latitude=42.9369,
    longitude=0.1411,
    altitude=2877.0,
    time_index=0  # Premier pas de temps
)
```

### Q4 : Comment gérer plusieurs fichiers WRF ?

```python
import glob
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Lister tous les fichiers
wrf_files = sorted(glob.glob('wrfout_d01_*'))

for wrf_file in wrf_files:
    print(f"\nTraitement de {wrf_file}")
    with WRFTemperatureProvider(wrf_file) as wrf:
        temp = wrf.get_temperature_celsius(
            latitude=42.9369,
            longitude=0.1411,
            altitude=2877.0,
            time_index=0
        )
        print(f"  Température: {temp:.2f} °C")
```

### Q5 : L'interpolation est-elle linéaire ?

Oui, le module utilise une interpolation **linéaire** pour l'altitude. Pour les coordonnées horizontales, wrf-python utilise le point de grille le plus proche.

### Q6 : Puis-je extraire d'autres variables que la température ?

Le module actuel est spécialisé pour la température. Pour d'autres variables (humidité, vent, etc.), vous pouvez :

1. Utiliser directement wrf-python :
```python
from wrf import getvar
import netCDF4

ncfile = netCDF4.Dataset('wrfout_d01_2024-01-01_00:00:00')
rh = getvar(ncfile, "rh")  # Humidité relative
ua = getvar(ncfile, "ua")  # Composante U du vent
```

2. Étendre la classe `WRFTemperatureProvider`

### Q7 : Comment obtenir des fichiers WRF ?

Les fichiers WRF peuvent être obtenus de plusieurs façons :

1. **Exécuter WRF localement** (nécessite expertise)
2. **Données publiques** : Certains centres météo publient des sorties WRF
3. **Collaborations** avec centres de recherche
4. **Services commerciaux** de prévisions météo

---

## 📚 Ressources

- **wrf-python documentation** : https://wrf-python.readthedocs.io/
- **xarray documentation** : https://xarray.pydata.org/
- **WRF User Guide** : https://www2.mmm.ucar.edu/wrf/users/
- **NetCDF** : https://www.unidata.ucar.edu/software/netcdf/

---

## 🤝 Support

Pour toute question ou problème :
1. Consultez d'abord cette documentation
2. Vérifiez les exemples dans `/examples/wrf_temperature_example.py`
3. Ouvrez une issue sur le dépôt du projet

---

**Bon calculs ! 🌡️**
