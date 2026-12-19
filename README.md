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

### Lancement
```
:: 1. mettre ton token GitHub
set GITHUB_TOKEN=ghp_TON_TOKEN
::    (ou copier .env.example -> .env puis remplir)

:: 2. lancer
python client.py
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
Le token sert au client pour **pousser les données** dans ce repo. Mets-le via `GITHUB_TOKEN` (variable d'environnement ou fichier `.env`), pas en dur dans le code.

*(Classic token avec scope `repo`, ou Fine-grained avec Contents: Read/Write.)*
