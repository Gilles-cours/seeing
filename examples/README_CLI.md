# 🖥️ Utilisation en Ligne de Commande - Profils de Température WRF

Script : `plot_wrf_temperature.py`

Ce script permet de tracer des profils verticaux de température WRF **directement depuis la ligne de commande** avec des arguments flexibles.

---

## 🚀 Installation

```bash
# Installer toutes les dépendances
pip install -r requirements-wrf.txt

# OU installer manuellement (avec géolocalisation)
pip install wrf-python netCDF4 matplotlib numpy geopy
```

---

## 📖 Utilisation

### Syntaxe générale

```bash
python plot_wrf_temperature.py [OPTIONS]
```

### Options requises

| Option | Description | Exemple |
|--------|-------------|---------|
| `--date` | Date au format AAAA-MM-JJ | `--date 2025-12-21` |
| `--time` | Heure UTC au format HH:MM | `--time 00:00` |
| `--wrf` | Chemin vers le fichier WRF | `--wrf wrfout_d01_2025-12-21_00:00:00` |

**Localisation** (choisir l'une des deux options) :
- **Option 1** : Coordonnées directes
  - `--lat` : Latitude en degrés décimaux
  - `--lon` : Longitude en degrés décimaux
  - `--alt` : Altitude en mètres (optionnel)

- **Option 2** : Nom de lieu (géolocalisation)
  - `--location` : Nom du lieu (ex: "Brunissard, France")
  - `--alt` : Altitude en mètres (optionnel, recommandé)

### Options facultatives

| Option | Description | Défaut |
|--------|-------------|--------|
| `--max-alt` | Altitude maximale du profil (m) | 20000 |
| `--name` | Nom du site pour le titre | Nom du lieu ou coordonnées |
| `--output` | Fichier de sortie PNG | Aucun (affichage uniquement) |
| `--no-show` | Ne pas afficher le graphique | Affichage activé |

---

## 📋 Exemples

### Exemple 1 : Brunissard avec coordonnées directes

```bash
python plot_wrf_temperature.py \
    --lat 44.8517 \
    --lon 6.6175 \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00 \
    --wrf wrfout_d01_2025-12-21_00:00:00
```

### Exemple 2 : Brunissard avec nom de lieu

```bash
python plot_wrf_temperature.py \
    --location "Brunissard, France" \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00 \
    --wrf wrfout_d01_2025-12-21_00:00:00
```

### Exemple 3 : Paris à midi

```bash
python plot_wrf_temperature.py \
    --location "Paris, France" \
    --date 2025-12-21 \
    --time 12:00 \
    --wrf wrfout_d01_2025-12-21_12:00:00
```

### Exemple 4 : Pic du Midi avec sauvegarde

```bash
python plot_wrf_temperature.py \
    --lat 42.9369 \
    --lon 0.1411 \
    --alt 2877 \
    --date 2025-12-21 \
    --time 00:00 \
    --wrf wrfout_d01_2025-12-21_00:00:00 \
    --output pic_du_midi_profile.png \
    --name "Pic du Midi"
```

### Exemple 5 : Profil jusqu'à 15 km seulement

```bash
python plot_wrf_temperature.py \
    --location "Brunissard, France" \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00 \
    --wrf wrfout_d01_2025-12-21_00:00:00 \
    --max-alt 15000
```

### Exemple 6 : Sauvegarder sans afficher

```bash
python plot_wrf_temperature.py \
    --location "Brunissard, France" \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00 \
    --wrf wrfout_d01_2025-12-21_00:00:00 \
    --output profil.png \
    --no-show
```

---

## 🌍 Géolocalisation (option --location)

### Avantages

- ✅ Pas besoin de connaître les coordonnées exactes
- ✅ Recherche automatique via OpenStreetMap (Nominatim)
- ✅ Fonctionne pour la plupart des villes et lieux connus

### Limitations

- ⚠️ L'altitude n'est **pas** déterminée automatiquement
- ⚠️ Nécessite la bibliothèque `geopy`
- ⚠️ Nécessite une connexion Internet

### Installation de geopy

```bash
pip install geopy
```

### Format du nom de lieu

```bash
# Ville simple
--location "Paris, France"

# Village avec département
--location "Brunissard, Hautes-Alpes, France"

# Site spécifique
--location "Pic du Midi, France"

# Coordonnées géographiques si le nom ne marche pas
--location "Mont Blanc"
```

### ⚠️ Important : Spécifier l'altitude

Même avec `--location`, il est **fortement recommandé** de spécifier l'altitude avec `--alt` :

```bash
python plot_wrf_temperature.py \
    --location "Brunissard, France" \
    --alt 1700 \  # ← IMPORTANT pour la précision
    --date 2025-12-21 \
    --time 00:00 \
    --wrf wrfout_d01_2025-12-21_00:00:00
```

---

## 📅 Format de Date et Heure

### Date : `--date AAAA-MM-JJ`

```bash
--date 2025-12-21    # 21 décembre 2025
--date 2025-01-01    # 1er janvier 2025
--date 2025-06-15    # 15 juin 2025
```

### Heure : `--time HH:MM`

```bash
--time 00:00    # Minuit UTC
--time 12:00    # Midi UTC
--time 18:30    # 18h30 UTC
--time 06:45    # 6h45 UTC
```

⚠️ **Important** : L'heure est en **UTC** (Temps Universel Coordonné)

**Conversion pour la France** :
- Heure d'hiver : UTC + 1h (CET)
- Heure d'été : UTC + 2h (CEST)

Exemples :
- 00:00 UTC = 01:00 heure de Paris (hiver) = 02:00 heure de Paris (été)
- 12:00 UTC = 13:00 heure de Paris (hiver) = 14:00 heure de Paris (été)

---

## 📂 Fichier WRF

### Format attendu

```bash
wrfout_d<domain>_AAAA-MM-JJ_HH:MM:SS
```

Exemples :
```bash
wrfout_d01_2025-12-21_00:00:00
wrfout_d02_2025-12-21_12:00:00
wrfout_d03_2025-06-15_18:00:00
```

### Chemin du fichier

Vous pouvez spécifier :

```bash
# Fichier dans le répertoire courant
--wrf wrfout_d01_2025-12-21_00:00:00

# Chemin relatif
--wrf ../data/wrf/wrfout_d01_2025-12-21_00:00:00

# Chemin absolu
--wrf /home/user/wrf_data/wrfout_d01_2025-12-21_00:00:00
```

---

## 📊 Sortie du script

### Ce qui est affiché

1. **Résumé des paramètres**
   ```
   PARAMÈTRES DE L'EXTRACTION
   Lieu           : Brunissard, France
   Latitude       : 44.8517°N
   Longitude      : 6.6175°E
   Altitude       : 1700 m
   Date           : 21/12/2025
   Heure UTC      : 00:00
   ```

2. **Extraction du profil**
   ```
   ✓ Profil extrait : 45 niveaux verticaux
     Altitude min   : 650 m
     Altitude max   : 19840 m
     Temp. au sol   : -2.3 °C
     Temp. à 1700m  : -4.1 °C
   ```

3. **Statistiques**
   ```
   📊 STATISTIQUES DU PROFIL
   Température minimale : -58.7 °C à 19840 m
   Température maximale : -2.3 °C à 650 m
   Gradient thermique   : -6.52 °C/km
   Altitude 0°C         : 950 m
   ```

4. **Graphique**
   - Profil température vs altitude
   - Marqueur rouge au niveau du site
   - Température à l'altitude du site

### Fichier de sortie

Si `--output` est spécifié :
- Format : PNG haute résolution (300 DPI)
- Prêt pour publication/rapport

---

## 🔧 Aide en ligne de commande

Pour voir toutes les options :

```bash
python plot_wrf_temperature.py --help
```

Affiche :
```
usage: plot_wrf_temperature.py [-h] (--location LOCATION | --lat LAT)
                                [--lon LON] [--alt ALT] --date DATE
                                --time TIME --wrf WRF
                                [--max-alt MAX_ALT] [--name NAME]
                                [--output OUTPUT] [--no-show]

Trace le profil vertical de température depuis un fichier WRF.

Localisation (choisir l'une des options):
  --location LOCATION, --lieu LOCATION
                        Nom du lieu (ex: "Brunissard, France")
  --lat LAT, --latitude LAT
                        Latitude en degrés décimaux (ex: 44.8517)
  --lon LON, --longitude LON
                        Longitude en degrés décimaux (ex: 6.6175)
  --alt ALT, --altitude ALT
                        Altitude du site en mètres (ex: 1700)

Date et heure:
  --date DATE           Date au format AAAA-MM-JJ (ex: 2025-12-21)
  --time TIME, --heure TIME
                        Heure UTC au format HH:MM (ex: 00:00 ou 14:30)

  --wrf WRF             Chemin vers le fichier WRF NetCDF
  --max-alt MAX_ALT     Altitude maximale du profil en mètres (défaut: 20000)
  --name NAME, --nom NAME
                        Nom du site pour le titre du graphique
  --output OUTPUT, -o OUTPUT
                        Nom du fichier de sortie PNG
  --no-show             Ne pas afficher le graphique (juste sauvegarder)
```

---

## ⚠️ Dépannage

### Erreur : "Lieu non trouvé"

```bash
⚠️  ERREUR : Lieu 'Brunisard' non trouvé
```

**Solutions** :
- Vérifier l'orthographe : `Brunissard` pas `Brunisard`
- Ajouter le pays : `"Brunissard, France"`
- Utiliser les coordonnées directes : `--lat 44.8517 --lon 6.6175`

### Erreur : "geopy n'est pas installé"

```bash
⚠️  ERREUR : La bibliothèque geopy n'est pas installée
```

**Solution** :
```bash
pip install geopy
```

### Erreur : "Fichier WRF non trouvé"

```bash
⚠️  ERREUR : Fichier WRF non trouvé: wrfout_d01_2025-12-21_00:00:00
```

**Solutions** :
- Vérifier que le fichier existe
- Utiliser le chemin absolu
- Vérifier que la date correspond au fichier WRF

### Erreur : "Format de date invalide"

```bash
⚠️  ERREUR : Format de date/heure invalide
```

**Solution** :
- Format date : `AAAA-MM-JJ` (ex: `2025-12-21`)
- Format heure : `HH:MM` (ex: `00:00`)

---

## 🎯 Cas d'usage typiques

### 1. Analyse rapide d'un site

```bash
python plot_wrf_temperature.py \
    --location "Brunissard, France" \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00 \
    --wrf wrfout_d01_2025-12-21_00:00:00
```

### 2. Génération de rapports

```bash
# Créer plusieurs profils pour différentes heures
for hour in 00 06 12 18; do
    python plot_wrf_temperature.py \
        --lat 44.8517 --lon 6.6175 --alt 1700 \
        --date 2025-12-21 --time ${hour}:00 \
        --wrf wrfout_d01_2025-12-21_${hour}:00:00 \
        --output brunissard_${hour}h.png \
        --no-show
done
```

### 3. Comparaison de sites

```bash
# Script bash pour comparer plusieurs sites
sites=(
    "Brunissard,France,44.8517,6.6175,1700"
    "Pic du Midi,France,42.9369,0.1411,2877"
)

for site_info in "${sites[@]}"; do
    IFS=',' read -r name country lat lon alt <<< "$site_info"
    python plot_wrf_temperature.py \
        --lat $lat --lon $lon --alt $alt \
        --date 2025-12-21 --time 00:00 \
        --wrf wrfout_d01_2025-12-21_00:00:00 \
        --name "$name" \
        --output "${name// /_}_profile.png" \
        --no-show
done
```

---

## 📚 Voir aussi

- **Guide WRF complet** : `docs/WRF_TEMPERATURE_GUIDE.md`
- **Guide tracé** : `docs/PLOT_TEMPERATURE_GUIDE.md`
- **Module Python** : `src/astro_seeing/wrf_temperature.py`

---

**Bon tracés ! 🌡️📈**
