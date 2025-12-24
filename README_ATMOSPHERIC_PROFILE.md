# 🌍 Profils Atmosphériques depuis Open-Meteo

Script pour récupérer et tracer automatiquement les profils atmosphériques **sans besoin de fichier WRF local**.

## ✨ Fonctionnalités

Le script `get_atmospheric_profile.py` récupère automatiquement depuis **Open-Meteo** :

✅ **Température T(z)** en fonction de l'altitude
✅ **Température potentielle θ(z)** - Calculée avec θ = T × (P₀/P)^(R/cp)
✅ **Composante zonale du vent u(z)** - Positive vers l'Est
✅ **Composante méridienne du vent v(z)** - Positive vers le Nord
✅ **Vitesse totale du vent V(z) = √(u² + v²)**

### Formules utilisées

**Température potentielle :**
```
θ = T × (P₀/P)^(R/cp)
où P₀ = 1000 hPa, R/cp = 0.286
```

**Composantes du vent :**
```
u = -V × sin(θ)  (composante zonale, Est+)
v = -V × cos(θ)  (composante méridienne, Nord+)
où θ est la direction d'où vient le vent
```

---

## 🚀 Installation

```bash
# Dépendances nécessaires
pip install requests matplotlib numpy geopy

# Déjà installées si vous avez fait :
pip install -r requirements-wrf.txt
```

---

## 📖 Utilisation

### Exemple 1 : Brunissard avec coordonnées

```bash
python get_atmospheric_profile.py \
    --lat 44.8517 \
    --lon 6.6175 \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00
```

### Exemple 2 : Brunissard avec nom de lieu

```bash
python get_atmospheric_profile.py \
    --location "Brunissard, France" \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00
```

### Exemple 3 : Paris aujourd'hui

```bash
python get_atmospheric_profile.py \
    --location "Paris, France" \
    --date 2024-12-23 \
    --time 12:00
```

### Exemple 4 : Données historiques (>5 jours)

```bash
python get_atmospheric_profile.py \
    --location "Brunissard, France" \
    --alt 1700 \
    --date 2024-01-01 \
    --time 00:00 \
    --archive
```

### Exemple 5 : Sauvegarder sans afficher

```bash
python get_atmospheric_profile.py \
    --lat 44.8517 \
    --lon 6.6175 \
    --alt 1700 \
    --date 2025-12-21 \
    --time 00:00 \
    --output profils_brunissard.png \
    --no-show
```

---

## 📊 Sortie du script

### Graphiques (4 panneaux)

1. **Profil de Température**
   - Température T(z) (bleu)
   - Température potentielle θ(z) (rouge pointillé)

2. **Composante Zonale du Vent**
   - u(z) en m/s (positif = vers l'Est)

3. **Composante Méridienne du Vent**
   - v(z) en m/s (positif = vers le Nord)

4. **Vitesse du Vent**
   - V(z) = √(u² + v²) en m/s

### Statistiques affichées

```
📊 TEMPÉRATURE
  Min : -58.3 °C à 16180 m
  Max : 5.2 °C à 123 m
  Gradient moyen : -6.45 °C/km

💨 VENT
  Vitesse max : 45.2 m/s à 9764 m
  u max : 38.5 m/s (vers l'Est)
  u min : -12.3 m/s (vers l'Ouest)
  v max : 15.7 m/s (vers le Nord)
  v min : -25.4 m/s (vers le Sud)

🌡️  TEMPÉRATURE POTENTIELLE θ
  Min : 220.5 °C
  Max : 305.8 °C
  Gradient dθ/dz : 4.52 K/km (atmosphère stable)
```

---

## 📋 Options disponibles

### Obligatoires

| Option | Description | Exemple |
|--------|-------------|---------|
| `--date` | Date AAAA-MM-JJ | `--date 2025-12-21` |
| `--time` | Heure UTC HH:MM | `--time 00:00` |

**Localisation** (un des deux) :
- `--lat` + `--lon` : Coordonnées directes
- `--location` : Nom du lieu

### Optionnelles

| Option | Description | Défaut |
|--------|-------------|--------|
| `--alt` | Altitude du site (m) | 0 |
| `--archive` | Forcer API Archive | Auto |
| `--name` | Nom pour le titre | Lieu |
| `--output` | Fichier PNG de sortie | Aucun |
| `--no-show` | Ne pas afficher | Affiche |

---

## 🌐 Source des données : Open-Meteo

### API utilisées

1. **Forecast API** (données récentes < 5 jours)
   - URL: `https://api.open-meteo.com/v1/forecast`
   - Données : 92 jours passés + 16 jours futurs
   - Gratuit, sans clé API

2. **Archive API** (données historiques)
   - URL: `https://archive-api.open-meteo.com/v1/archive`
   - Données : depuis 1940
   - Gratuit, sans clé API

### Niveaux de pression disponibles

Le script récupère les données aux niveaux suivants (hPa) :
```
1000, 975, 950, 925, 900, 850, 800, 700, 600, 500,
400, 300, 250, 200, 150, 100, 70, 50, 30
```

Correspondance approximative altitude-pression :
- **1000 hPa** ≈ 0-100 m (niveau mer)
- **850 hPa** ≈ 1500 m
- **700 hPa** ≈ 3000 m
- **500 hPa** ≈ 5500 m
- **300 hPa** ≈ 9000 m
- **200 hPa** ≈ 12000 m
- **100 hPa** ≈ 16000 m
- **30 hPa** ≈ 24000 m

---

## 🔬 Variables calculées

### Température potentielle θ

La température potentielle est la température qu'aurait une parcelle d'air si elle était ramenée adiabatiquement à 1000 hPa.

**Intérêt** :
- Conservée lors des mouvements adiabatiques
- Indicateur de stabilité atmosphérique
- Si dθ/dz > 0 → Atmosphère stable
- Si dθ/dz < 0 → Atmosphère instable

### Composantes du vent

**Convention météorologique** :
- Direction : d'où vient le vent
  - 0° = Nord
  - 90° = Est
  - 180° = Sud
  - 270° = Ouest

**Composantes** :
- **u (zonale)** : positive vers l'Est
- **v (méridienne)** : positive vers le Nord

**Exemple** :
- Vent d'Ouest (270°) à 10 m/s → u = +10 m/s, v = 0 m/s
- Vent du Nord (0°) à 10 m/s → u = 0 m/s, v = -10 m/s

---

## 📈 Exemples de résultats

### Atmosphère stable

```
Gradient dθ/dz : +4.5 K/km (stable)
```
→ Bon pour le seeing astronomique (peu de turbulence)

### Atmosphère instable

```
Gradient dθ/dz : -2.1 K/km (instable)
```
→ Mauvais pour le seeing (forte turbulence)

### Jet stream

```
Vitesse max : 65.3 m/s à 9500 m
u = 60.2 m/s (fort vent d'Ouest)
```
→ Jet stream typique à ~9-10 km d'altitude

---

## 🆚 Comparaison avec WRF

| Caractéristique | WRF (fichiers locaux) | Open-Meteo (ce script) |
|-----------------|----------------------|------------------------|
| **Résolution verticale** | Très haute (50+ niveaux) | Moyenne (19 niveaux) |
| **Résolution horizontale** | Haute (1-10 km) | Moyenne (~10-30 km) |
| **Disponibilité** | Nécessite fichiers | Automatique en ligne |
| **Installation** | Complexe (Fortran) | Simple (pip) |
| **Données historiques** | Si fichiers sauvegardés | Depuis 1940 |
| **Variables** | Complètes | Essentielles |
| **Temps réel** | Non | Oui (jusqu'à -3h) |

---

## 💡 Applications

### Météorologie

- Analyse de la stabilité atmosphérique
- Étude du jet stream
- Prévision de la turbulence

### Astronomie

- Prévision du seeing (gradients thermiques)
- Analyse des conditions d'observation
- Étude de la turbulence optique

### Aviation

- Analyse du vent en altitude
- Planification de vol
- Prévision de turbulence

---

## ⚠️ Limitations

1. **Résolution verticale** : 19 niveaux (vs 50+ pour WRF)
2. **Résolution horizontale** : ~10-30 km (vs 1-10 km pour WRF)
3. **Délai des données** : ~3h pour données récentes
4. **Résolution temporelle** : 1 heure
5. **Altitude maximale** : ~24 km (30 hPa)

---

## 🔧 Dépannage

### Erreur : "requests n'est pas installé"

```bash
pip install requests
```

### Erreur : "geopy n'est pas installé"

```bash
pip install geopy
```

### Erreur : "Aucune donnée horaire reçue"

- Vérifiez la date (pas trop ancienne pour Forecast API)
- Utilisez `--archive` pour dates > 5 jours
- Vérifiez votre connexion Internet

### Pas de données pour une date très ancienne

```bash
# Pour dates anciennes, utilisez --archive
python get_atmospheric_profile.py \
    --location "Paris, France" \
    --date 2020-01-01 \
    --time 12:00 \
    --archive
```

---

## 📚 Documentation

- **Open-Meteo API** : https://open-meteo.com/
- **Documentation Forecast** : https://open-meteo.com/en/docs
- **Documentation Archive** : https://open-meteo.com/en/docs/historical-weather-api

---

## ✅ Résumé

**Ce script est parfait si vous voulez** :
- ✅ Récupérer des profils atmosphériques **sans fichier WRF**
- ✅ Données **automatiques depuis Internet**
- ✅ Calculs de **θ, u, v** inclus
- ✅ **Aucune installation complexe**
- ✅ Données **historiques depuis 1940**

**Utiliser WRF si vous avez besoin de** :
- 🎯 Résolution verticale très fine
- 🎯 Résolution horizontale haute
- 🎯 Variables complètes du modèle
- 🎯 Contrôle total sur la simulation

---

**Bon profils atmosphériques ! 🌡️💨📊**
