# 🏴‍☠️ WoSB Marché

Application pour suivre le **marché des prix de World of Sea Battle (WoSB)** — hébergé gratuitement sur GitHub Pages.

## 🌐 Le site web
Ouvre simplement 👉 **`https://EmpireDesPirates.github.io/wosb-marche/`**
- `index.html` = le site
- `fallback_data.js` = données de secours hors ligne
- `data.json` = dernier snapshot du marché

## 🖥️ Le client (capture OCR + réseau)
Le client tourne **sur ton PC** et pousse les prix dans le repo pour que le site se mette à jour.

### Installation (Windows)
```
git clone https://github.com/EmpireDesPirates/wosb-marche.git
cd wosb-marche/client
setup.bat            :: verifie Python + Tesseract OCR + deps Python
```

### 1. Configurer le token GitHub (une seule fois)
Deux méthodes, au choix :

```bat
:: A) Fichier .env (recommandé, ne se perd pas entre les sessions)
cd wosb-marche/client
copy .env.example .env
::    puis édite .env -> GITHUB_TOKEN=ghp_TON_TOKEN
```
```bat
:: B) Variable d'environnement
set GITHUB_TOKEN=ghp_TON_TOKEN
```

> Le client lit d'abord le fichier `.env`, puis la variable d'environnement, puis le fallback codé. Le token n'est **pas** stocké en clair dans `client.py` poussé (secret-scanning GitHub) — il vit dans ton `.env`.

### 2. Lancer
```
python client.py                    :: auto (API d'abord, OCR sinon)
python client.py --mode api --server eu1
python client.py --loop 3600        :: toutes les heures
```

Le client capture les prix via **OCR (Tesseract)** et/ou **réseau (WOSB API)**, puis met à jour `data.json` sur GitHub, donc le site se rafraîchit tout seul.

## 📁 Structure
```
wosb-marche/
├── index.html          site web
├── fallback_data.js    données hors ligne
├── data.json           snapshot marché
├── css/ js/ api/
└── client/             ★ le client OCR/réseau
    ├── client.py
    ├── requirements.txt
    ├── setup.bat
    ├── .env.example
    └── README.md
```

## ⚙️ Dépendances
- **Python 3.8+** → https://python.org
- **Tesseract OCR** → https://github.com/UB-Mannheim/tesseract/wiki  (installer `tesseract-ocr-w64-setup-*.exe`)
- **Python deps** → `pip install -r requirements.txt`

## 🔑 Token GitHub
Le token sert au client pour **pousser les données** dans ce repo.
- **Classic** token → scope `repo` suffit.
- **Fine-grained** → Contents: Read/Write.

Mets-le via `client/.env` (copie de `.env.example`) ou la variable d'environnement `GITHUB_TOKEN`, **pas en dur dans le code** — sinon GitHub secret-scanning bloque le push du fichier.

## ⚙️ Variables d'environnement

| Variable | Défaut | Description |
|----------|---------|-------------|
| `GITHUB_TOKEN` | *(fallback codé)* | Token GitHub avec accès au repo |
| `GITHUB_REPO` | `EmpireDesPirates/wosb-marche` | Repo cible |
| `SERVER` | `world` | Serveur WoSB à scraper |
| `WOsB_SCREENSHOT` | `market_screenshot.png` | Screenshot par défaut (mode ocr) |
