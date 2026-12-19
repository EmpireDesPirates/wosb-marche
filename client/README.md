# 🦑 WoSB Market Client

Client de capture des prix du marché **World of Sea Battle** → pousse un `data.json` sur GitHub Pages.

---

## ⚡ Démarrage rapide

```bat
:: 1. Setup (1 seule fois)
setup.bat

:: 2. Pousser les prix (API wosbplanner)
python client.py

:: 3. Pousser toutes les heures (serveur)
python client.py --loop 3600
```

---

## 🎯 Les 4 modes

| Mode | Commande | Description |
|------|----------|-------------|
| **auto** | `python client.py` | API wosbplanner d'abord, OCR du screenshot sinon **(défaut)** |
| **api** | `python client.py --mode api` | API wosbplanner uniquement (29 goods, 16 ports) |
| **ocr** | `python client.py --mode ocr` | OCR du screenshot (Tesseract requis) |
| **github** | `python client.py --mode github` | Lit `data.json` depuis GitHub, remanie, repousse (sync) |

---

## 📋 Prérequis

### Déjà installés (pip)
```
pip install requests pytesseract Pillow mss
```

### Tesseract OCR (pour le mode ocr)
1. Télécharge : https://github.com/UB-Mannheim/tesseract/wiki
2. Cherche `tesseract-ocr-w64-setup-*.exe`
3. Installe (garde le dossier `Tesseract-OCR` dans `C:\Program Files`)
4. Ajoute `C:\Program Files\Tesseract-OCR` au PATH (ou relance le setup.bat)

---

## 🖥️ Utiliser avec un screenshot

```bat
:: Capture du marché (Windows + Win+Shift+S → coller dans Paint → PNG)
python client.py --mode ocr --screenshot ma_capture.png
```

Le client extrait automatiquement les biens et prix via Tesseract OCR.

---

## 🔄 Mode loop (serveur)

```bat
:: Toutes les heures (3600 secondes)
python client.py --loop 3600

:: Toutes les 10 minutes
python client.py --loop 600
```

Le client tourne en continu, pousse `data.json` sur GitHub.

---

## ⚙️ Variables d'environnement

| Variable | Défaut | Description |
|----------|--------|-------------|
| `GITHUB_TOKEN` | *(hardcodé)* | Token GitHub avec accès au repo |
| `WOsB_SCREENSHOT` | `market_screenshot.png` | Screenshot par défaut |

---

## 📡 API utilisée

```
https://wosbplanner.com/mercado-api.php?action=prices&server=eu1
```

Retourne 29 goods, 16 ports (eu1), prix par port.
Serveur `na1` pour l'Europe.

---

## 📁 Structure

```
client/
├── client.py          # Le client principal
├── requirements.txt   # Depances Python
├── setup.bat          # Setup automatique (Tesseract + pip)
└── README.md          # Ce fichier
```

---

## 🔧 GitHub

```
Repo: EmpireDesPirates/wosb-marche
Pages: https://empiredespirates.github.io/wosb-marche/
API:  https://wosbplanner.com/mercado-api.php
```

Le client pousse `data.json` sur le repo. Le site le lit depuis GitHub Pages.
