"""
WoSB Market Client — capture prix + push GitHub
================================================
Modes:
  - auto  : API wosbplanner d'abord, sinon OCR du screenshot (défaut)
  - api   : API wosbplanner uniquement
  - ocr   : OCR du screenshot uniquement
  - github: lit data.json depuis GitHub, remanie, repousse (sync)

Usage:
  python client.py
  python client.py --mode ocr --screenshot mon_screenshot.png
  python client.py --server na1
  python client.py --loop 3600
"""
import requests, os, sys, time, json, base64, argparse, re
from datetime import datetime, timezone

# ========================================
# Charger .env (si present) AVANT tout
# ========================================
def load_dotenv(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")):
    """Lit un .env simple KEY=VALUE et le pousse dans os.environ (sans ecraser)."""
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            k, v = k.strip(), v.strip().strip('"').strip("'")
            os.environ.setdefault(k, v)

load_dotenv()

try:
    import pytesseract
    from PIL import Image, ImageEnhance, ImageFilter
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

TESSERACT_OK = False
if HAS_OCR:
    try:
        pytesseract.get_tesseract_version()
        TESSERACT_OK = True
    except Exception:
        pass

# ========================================
# CONFIG
# ========================================
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "3NhRhEh0GEpByydDCUjFiHNXgGQ")
if not GITHUB_TOKEN or GITHUB_TOKEN == "ghp_xxx_mettre_ici":
    print("[!] GITHUB_TOKEN manquant. Copie .env.example -> .env et remplis le token.")
    print("    (https://github.com/settings/tokens, scope 'repo')")
GITHUB_REPO = "EmpireDesPirates/wosb-marche"
HEADERS_GH = {
    "Authorization": "Bearer " + GITHUB_TOKEN,
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}
WOSB_API = "https://wosbplanner.com/mercado-api.php?action=prices&server={server}"
SCREENSHOT_DEFAULT = os.environ.get("WOsB_SCREENSHOT", "market_screenshot.png")

# ========================================
# PORTS connus (42 ports eu1+na1)
# ========================================
ALL_PORTS = [
    "Nordberg", "Gelbion", "Everston", "Aldansk", "Severoangelsk",
    "North Bastion", "Brandport", "Fiji", "St. Jean", "South Bastion",
    "San Martinas", "San Cristobel", "Devios", "Nisogora", "West Bastion",
    "Sharhat", "Al-Khalif", "Aruba", "Assab", "Bord Radel", "Cala Coordi",
    "Campion", "Carabonne", "Cocky Creek", "Corniche", "Crescent Isle",
    "Dagger Point", "Dracowind", "Espada Oscura", "Falaise", "Fort Dorado",
    "Foxhaven", "Freeport", "Hibernia", "Isle of Elfa", "Jamaica", "King's Bay",
    "L'Armontade", "Lionheart", "Maracaibo", "Mont Evrand", "Morganca",
    "Nipmuck", "North Point", "Olga Bay", "Port of Reason", "Puerto Ferrovia",
    "Reddy Island", "Riojeda", "Saint Eustatius", "Sandy Shores", "Selenaia",
    "Sud Point", "Ter Verne", "Tortuga",
]

# ========================================
# GOODS connus (poids, niveau)
# ========================================
GOODS_META = {
    "Sugar": (20, 1), "Tobacco": (14, 1), "Cotton": (18, 1),
    "Coffee": (12, 2), "Cocoa": (10, 2), "Vanilla": (6, 3),
    "Cinnamon": (8, 2), "Silk": (10, 3), "Rugs": (25, 3),
    "Mango": (15, 2), "Wool": (20, 1), "Tea": (8, 2),
    "Muskets": (30, 3), "Tapestry": (22, 3), "Scarlet Poppy": (5, 3),
    "Grog": (10, 2), "Rum": (15, 2), "Beer": (20, 1),
    "Wine": (12, 2), "Spices": (8, 2), "Tools": (25, 2),
    "Cloth": (16, 1), "Iron": (30, 1), "Steel": (28, 2),
    "Wood": (22, 1), "Paper": (10, 2), "Pottery": (18, 2),
    "Glassware": (14, 3), "Jewelry": (6, 3), "Artwork": (8, 3),
    "Clocks": (12, 3), "Indigo": (10, 2), "Dye": (8, 2),
    "Cane": (18, 1), "Sugarcane": (20, 1), "Tobacco Leaves": (14, 1),
}

# ========================================
# GitHub helpers
# ========================================
def gh_get_sha(path):
    """SHA du fichier data.json (ou None)"""
    try:
        r = requests.get(f"https://api.github.com/repos/{GITHUB_REPO}/contents/{path}",
                         headers=HEADERS_GH, timeout=10)
        if r.ok:
            return r.json().get("sha")
    except Exception:
        pass
    return None

def gh_get_file(path):
    """Récupère le contenu base64 d'un fichier"""
    try:
        r = requests.get(f"https://api.github.com/repos/{GITHUB_REPO}/contents/{path}",
                         headers=HEADERS_GH, timeout=10)
        if r.ok:
            content_b64 = r.json().get("content")
            return base64.b64decode(content_b64).decode("utf-8")
    except Exception:
        pass
    return None

def gh_put_file(content_text, path, sha=None):
    """Pousse un fichier sur GitHub"""
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{path}"
    body = {"content": base64.b64encode(content_text.encode("utf-8")).decode("utf-8"),
            "message": f"client: update {path} [{datetime.now(timezone.utc).isoformat()}]"}
    if sha:
        body["sha"] = sha
    try:
        r = requests.put(url, headers=HEADERS_GH, json=body, timeout=15)
        if r.status_code in (200, 201):
            return True
        else:
            print(f"[GitHub] {path} erreur {r.status_code}: {r.text[:200]}", file=sys.stderr)
    except Exception as e:
        print(f"[GitHub] {path} erreur: {e}", file=sys.stderr)
    return False

# ========================================
# Mode API wosbplanner
# ========================================
def fetch_wosb_api(server="eu1"):
    """Récupère la structure complète depuis wosbplanner"""
    print(f"[API] Fetch wosbplanner server={server}...", file=sys.stderr)
    try:
        r = requests.get(WOSB_API.format(server=server), timeout=15)
        if r.ok:
            d = r.json()
            if d and d.get("goods"):
                print(f"[API] {len(d['goods'])} goods récupérés", file=sys.stderr)
                return d
    except Exception as e:
        print(f"[API] Erreur: {e}", file=sys.stderr)
    return None

# ========================================
# Mode OCR
# ========================================
def ocr_extract_prices(img_path):
    """Extrait les prix depuis un screenshot du marché"""
    print(f"[OCR] Lecture: {img_path}", file=sys.stderr)
    try:
        img = Image.open(img_path).convert("L")
    except Exception as e:
        print(f"[OCR] Erreur lecture: {e}", file=sys.stderr)
        return None

    # Prétraitement
    img = img.filter(ImageFilter.MedianFilter(3))
    img = ImageEnhance.Contrast(img).enhance(2.0)

    try:
        # OCR complet
        text = pytesseract.image_to_string(img, config="--psm 6")
    except Exception as e:
        print(f"[OCR] Erreur tesseract: {e}", file=sys.stderr)
        return None

    prices_map = {}
    # Chercher les numéros et noms de ports
    port_pattern = re.compile(r"(?i)(" + "|".join(re.escape(p) for p in ALL_PORTS) + r")")
    num_pattern = re.compile(r"\b(\d{2,4})\b")

    lines = text.split("\n")
    current_good = None
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        # Ligne qui contient un nom de bien + un numéro = nouveau bien?
        found_good = re.search(r"(?i)\b(Sugar|Tobacco|Cotton|Coffee|Cocoa|Vanilla|Cinnamon|Silk|Rugs|Mango|Wool|Tea|Muskets|Tapestry|Scarlet Poppy|Grog|Rum|Beer|Wine|Spices|Tools|Cloth|Iron|Steel|Wood|Paper|Pottery|Glassware|Jewelry|Artwork|Clocks|Indigo|Dye|Cane|Sugarcane|Tobacco Leaves)\b", line_clean)
        if found_good:
            current_good = found_good.group(1)
        # Chercher les numéros de prix
        nums = num_pattern.findall(line_clean)
        if nums and current_good:
            ports_in_line = port_pattern.findall(line_clean)
            for p in ports_in_line:
                prices_map.setdefault(current_good, {})[p] = int(nums[0]) if nums else None

    if prices_map:
        print(f"[OCR] {len(prices_map)} biens détectés", file=sys.stderr)
    return prices_map

# ========================================
# Construire data.json depuis OCR prices
# ========================================
def build_data_from_prices(prices_map, server="eu1"):
    """Construit le format data.json attendu par le site"""
    ports = ALL_PORTS[:16] if server == "eu1" else ALL_PORTS[:6]
    goods_out = []

    for name, port_prices in prices_map.items():
        weight, level = GOODS_META.get(name, (0, 0))
        prices = {p: port_prices.get(p) for p in ports}
        goods_out.append({
            "name": name, "weight": weight, "level": level,
            "prices": prices, "buy": [],
        })

    return {
        "server": server,
        "goods": goods_out,
        "ports": ports,
        "allPorts": ALL_PORTS,
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "top": [],
        "me": None,
        "source": "ocr",
    }

# ========================================
# MAIN
# ========================================
def parse_args():
    parser = argparse.ArgumentParser(
        description="Client WoSB - capture OCR/API, push GitHub",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Exemples:
  python client.py                          # mode auto (API d'abord, OCR sinon)
  python client.py --mode api               # API wosbplanner uniquement
  python client.py --mode ocr               # OCR du screenshot
  python client.py --screenshot ma.png      # screenshot custom
  python client.py --server na1             # serveur NA1
  python client.py --loop 3600              # repousse toutes les heures
""",
    )
    parser.add_argument("--screenshot", default=SCREENSHOT_DEFAULT,
                        help="Chemin du screenshot PNG (défaut: market_screenshot.png)")
    parser.add_argument("--server", default="eu1", choices=["eu1", "na1"],
                        help="Serveur du marché")
    parser.add_argument("--mode", default="auto", choices=["ocr", "api", "auto", "github"],
                        help="Mode: auto (défaut), api, ocr, ou github (sync)")
    parser.add_argument("--loop", type=int, default=0,
                        help="Répéter toutes les N secondes (0 = une seule fois)")
    return parser.parse_args()


def run_once(args):
    prices_map = None
    server_data = None
    source = ""

    # --- Mode GitHub sync ---
    if args.mode == "github":
        raw = gh_get_file("data.json")
        if raw:
            try:
                server_data = json.loads(raw)
                source = "github"
            except Exception:
                pass

    # --- Mode OCR ---
    if not server_data and args.mode in ("ocr", "auto"):
        if HAS_OCR and TESSERACT_OK and os.path.exists(args.screenshot):
            prices_map = ocr_extract_prices(args.screenshot)
            if prices_map and len(prices_map) > 2:
                source = "ocr"
        elif args.mode == "ocr":
            if not HAS_OCR:
                print("[Mode OCR] pytesseract pas installé (pip install pytesseract)", file=sys.stderr)
            elif not TESSERACT_OK:
                print("[Mode OCR] Binaire Tesseract introuvable (voir SETUP.md)", file=sys.stderr)
            elif not os.path.exists(args.screenshot):
                print(f"[Mode OCR] Screenshot introuvable: {args.screenshot}", file=sys.stderr)

    if prices_map and len(prices_map) > 2:
        server_data = build_data_from_prices(prices_map, args.server)
        print(f"[Mode] {source.upper()} -> {len(prices_map)} items", file=sys.stderr)

    # --- Mode API ---
    if not server_data and (args.mode in ("api", "auto") or prices_map is None):
        server_data = fetch_wosb_api(args.server)
        source = "api"

    if not server_data:
        print("❌ Aucune donnée (ni OCR ni API ni GitHub)", file=sys.stderr)
        return False

    data_json = json.dumps(server_data, indent=2, ensure_ascii=False)
    print(f"[Data] {len(server_data.get('goods',[]))} goods prêts (source: {source})", file=sys.stderr)

    # Récupérer le SHA
    sha = gh_get_sha("data.json")
    if sha:
        print("[GitHub] data.json existant, update", file=sys.stderr)
    else:
        print("[GitHub] Premier data.json", file=sys.stderr)

    ok = gh_put_file(data_json, "data.json", sha)
    if ok:
        print(f"\n✅ Terminé ! Source: {source}\n", file=sys.stderr)
    return ok


def main():
    args = parse_args()

    if args.loop > 0:
        print(f"[Loop] Toutes les {args.loop}s (Ctrl+C pour arrêter)", file=sys.stderr)
        while True:
            try:
                run_once(args)
            except Exception as e:
                print(f"[Loop] Erreur: {e}", file=sys.stderr)
            time.sleep(args.loop)
    else:
        run_once(args)


if __name__ == "__main__":
    main()
