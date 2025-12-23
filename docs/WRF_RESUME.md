# 📦 Résumé : Module WRF Temperature Provider

## ✅ Ce qui a été créé

### 1. Module principal : `wrf_temperature.py`

**Localisation :** `/src/astro_seeing/wrf_temperature.py`

**Contenu :**
- ✅ Classe `WRFTemperatureProvider` : Extraction de température depuis fichiers WRF
- ✅ Fonction `get_wrf_temperature()` : Fonction utilitaire simple
- ✅ Support de 2 backends : `wrf-python` (recommandé) et `xarray`
- ✅ Méthodes disponibles :
  - `get_temperature()` : Température en Kelvin
  - `get_temperature_celsius()` : Température en Celsius
  - `get_temperature_profile()` : Profil vertical complet
- ✅ Support du context manager (`with` statement)

### 2. Exemples : `wrf_temperature_example.py`

**Localisation :** `/examples/wrf_temperature_example.py`

**5 exemples complets :**
1. Utilisation basique avec wrf-python
2. Profil vertical de température
3. Backend alternatif avec xarray
4. Fonction utilitaire
5. Série temporelle

### 3. Documentation : `WRF_TEMPERATURE_GUIDE.md`

**Localisation :** `/docs/WRF_TEMPERATURE_GUIDE.md`

**Contenu complet :**
- 📚 Guide d'installation
- 📖 Concepts de base (fichiers WRF, coordonnées, temps)
- 🚀 Exemples d'utilisation détaillés
- ⚖️ Comparaison des backends
- ❓ FAQ complète
- 🔗 Ressources et liens utiles

### 4. Tests : `test_wrf_temperature.py`

**Localisation :** `/tests/test_wrf_temperature.py`

**Tests couverts :**
- ✅ Gestion des erreurs (fichier inexistant, backend invalide)
- ✅ Validation des paramètres
- ✅ Context manager
- ✅ Conversion Kelvin ↔ Celsius
- ✅ Cas limites et edge cases
- ✅ Tests avec mocks (pas besoin de fichiers WRF réels)

### 5. Fichiers de configuration

**Nouveaux fichiers :**
- `requirements-wrf.txt` : Dépendances pour WRF
- `docs/WRF_RESUME.md` : Ce fichier
- Mise à jour de `src/astro_seeing/__init__.py` : Export des nouvelles classes
- Mise à jour de `README.md` : Mention de la nouvelle fonctionnalité

---

## 📥 Données d'entrée et de sortie

### Entrées

```python
# Paramètres requis
latitude: float          # Latitude en degrés décimaux (-90 à +90)
longitude: float         # Longitude en degrés décimaux (-180 à +180)
altitude: float          # Altitude en mètres au-dessus du niveau de la mer

# Temps (un des deux requis)
datetime_obj: datetime   # Date et heure Python
time_index: int         # OU index dans le fichier WRF (0, 1, 2, ...)
```

### Sortie

```python
température: float      # En Kelvin ou Celsius selon la méthode
```

---

## 🔧 Comment utiliser

### Installation rapide

```bash
# Option 1 : wrf-python (recommandé)
pip install wrf-python netCDF4

# Option 2 : xarray (alternatif)
pip install xarray netCDF4

# OU utiliser le fichier requirements
pip install -r requirements-wrf.txt
```

### Utilisation minimale

```python
from datetime import datetime
from astro_seeing import WRFTemperatureProvider

# Ouvrir un fichier WRF
with WRFTemperatureProvider('wrfout_d01_2024-01-01_00:00:00') as wrf:
    # Extraire température
    temp = wrf.get_temperature_celsius(
        latitude=42.9369,
        longitude=0.1411,
        altitude=2877.0,
        datetime_obj=datetime(2024, 1, 1, 12, 0, 0)
    )
    print(f"Température: {temp:.2f} °C")
```

### Utilisation avancée

```python
# Profil vertical
altitudes, temperatures = wrf.get_temperature_profile(
    latitude=42.9369,
    longitude=0.1411,
    datetime_obj=datetime(2024, 1, 1, 12, 0, 0),
    max_altitude=15000  # jusqu'à 15 km
)

# Tracer le profil
import matplotlib.pyplot as plt
plt.plot(temperatures - 273.15, altitudes / 1000)
plt.xlabel('Température (°C)')
plt.ylabel('Altitude (km)')
plt.show()
```

---

## 🎯 Cas d'usage

### 1. Prévision de seeing astronomique

Extraire la température à différentes altitudes pour calculer les gradients thermiques (facteur clé du seeing).

### 2. Analyse de profils atmosphériques

Obtenir des profils verticaux complets pour l'étude de l'atmosphère.

### 3. Validation de modèles

Comparer les prévisions WRF avec des observations terrain.

### 4. Séries temporelles

Suivre l'évolution de la température dans le temps à un point fixe.

### 5. Cartographie spatiale

Extraire la température sur une grille de points pour créer des cartes.

---

## 📊 Bibliothèques Python pour WRF

### wrf-python ⭐ (Recommandé)

**Avantages :**
- Bibliothèque officielle NCAR
- Fonctions diagnostiques WRF intégrées
- Interpolation optimisée
- Support complet des variables WRF

**Installation :**
```bash
pip install wrf-python netCDF4
```

**Quand l'utiliser :**
- Pour des analyses WRF complexes
- Quand vous avez besoin de calculs diagnostiques
- Pour une précision maximale

### xarray (Alternative)

**Avantages :**
- Plus léger et rapide
- Écosystème Python scientifique riche
- Bonne intégration avec Pandas, Dask

**Installation :**
```bash
pip install xarray netCDF4
```

**Quand l'utiliser :**
- Pour des lectures simples
- Quand vous manipulez déjà des xarray.Dataset
- Pour minimiser les dépendances

---

## 🔍 Structure du code

```
seeing/
├── src/astro_seeing/
│   ├── wrf_temperature.py          # ← MODULE PRINCIPAL
│   └── __init__.py                 # ← Export WRFTemperatureProvider
├── examples/
│   └── wrf_temperature_example.py  # ← 5 EXEMPLES COMPLETS
├── tests/
│   └── test_wrf_temperature.py     # ← TESTS UNITAIRES
├── docs/
│   ├── WRF_TEMPERATURE_GUIDE.md    # ← DOCUMENTATION COMPLÈTE
│   └── WRF_RESUME.md               # ← CE FICHIER
├── requirements-wrf.txt            # ← DÉPENDANCES WRF
└── README.md                       # ← MIS À JOUR
```

---

## 🚀 Prochaines étapes possibles

### Extensions futures (optionnelles)

1. **Support d'autres variables WRF**
   - Humidité relative
   - Vent (vitesse, direction)
   - Pression

2. **Interpolation avancée**
   - Interpolation bilinéaire horizontale
   - Interpolation cubique verticale

3. **Optimisations**
   - Mise en cache des fichiers
   - Support multi-fichiers
   - Parallélisation

4. **Intégration avec seeing**
   - Calculer le seeing directement depuis WRF
   - Utiliser les profils WRF pour CN²

---

## 📝 Notes importantes

### Fichiers WRF

- Format : NetCDF (`.nc`)
- Nom typique : `wrfout_d<domain>_<date>_<time>`
- Contient : Variables 3D (lat, lon, altitude, temps)

### Coordonnées

- **Latitude/Longitude** : Grille native WRF (peut être curviligne)
- **Altitude** : Interpolée verticalement
- **Temps** : Peut être spécifié par datetime ou index

### Limitations

- Fichiers WRF peuvent être très volumineux (plusieurs Go)
- Interpolation horizontale = point de grille le plus proche
- Interpolation verticale = linéaire
- Nécessite accès aux fichiers WRF locaux ou via réseau

---

## ✅ Tests

Pour exécuter les tests :

```bash
# Tous les tests
pytest tests/test_wrf_temperature.py -v

# Un test spécifique
pytest tests/test_wrf_temperature.py::TestWRFTemperatureProvider::test_celsius_conversion -v

# Avec couverture
pytest tests/test_wrf_temperature.py --cov=astro_seeing.wrf_temperature
```

---

## 📞 Support

**Documentation :**
- Guide complet : `/docs/WRF_TEMPERATURE_GUIDE.md`
- Exemples : `/examples/wrf_temperature_example.py`
- Tests : `/tests/test_wrf_temperature.py`

**Ressources externes :**
- wrf-python : https://wrf-python.readthedocs.io/
- xarray : https://xarray.pydata.org/
- WRF : https://www2.mmm.ucar.edu/wrf/users/

---

**Créé le :** 2024-12-23
**Version :** 1.0
**Auteur :** Assistant Claude

🌡️ **Bon calculs de température WRF !** 🌡️
