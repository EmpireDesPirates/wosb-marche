# ⚓ WoSB Marché — Prix World of Sea Battle

Application web gratuite pour suivre les prix du marché de **World of Sea Battle** :
- 🟢 **Prix en direct** depuis l'API communautaire (WoSB Planner), mise à jour quotidienne
- 🛒 **Table du marché** : 29 marchandises × 16 ports, tri par colonne, recherche, moins/plus cher surlignés
- 🧭 **Meilleures routes** : combo Achat → Vente classé par profit / kg de soute
- ⚓ **Par port** : meilleures affaires à acheter / à vendre + saturation
- 🇪🇺/🇺🇸 Deux serveurs (EU1 / NA1)
- 📸 **Mode hors ligne** : une copie des prix est intégrée dans le fichier si l'API est bloquée (CORS)

C'est 100 % statique (un seul fichier `index.html`) : aucun serveur nécessaire.

---

## 🚀 Hébergement GRATUIT (au choix)

### Option 1 — Netlify (la plus simple, 2 minutes)
1. Va sur https://www.netlify.com et crée un compte gratuit
2. Fais glisser le dossier (ou `index.html`) sur https://app.netlify.com/drop
3. Ton site est en ligne immédiatement : `https://ton-site.netlify.app` ✨

### Option 2 — GitHub Pages (gratuit, avec dépôt)
1. Crée un dépôt GitHub, ex. `wosb-marche`
2. Upload `index.html` (+ ce README) dans le dépôt
3. Settings → Pages → branche `main`, dossier `/ (root)` → Save
4. Site servi sur `https://ton-pseudo.github.io/wosb-marche/`

### Option 3 — Cloudflare Pages
1. https://pages.cloudflare.com → "Upload" → glisse `index.html`
2. Déployé sur `https://ton-projet.pages.dev`

> 💡 Aucun de ces services ne nécessite de carte bancaire. Le fichier fait ~30 Ko.

---

## 🔌 Source des données
API publique fournie par la communauté **WoSB Planner** (wosbplanner.com) :
`https://wosbplanner.com/mercado-api.php?action=prices&server=eu1` (ou `na1`).
Les prix sont soumis par les joueurs avec captures d'écran du marché, mis à jour chaque jour.

## 🧪 Développement local
Double-clique sur `index.html` — ça marche directement dans le navigateur.
(En local, l'API peut être bloquée par CORS : l'app bascule automatiquement sur la copie intégrée, ou sur un proxy CORS public.)
