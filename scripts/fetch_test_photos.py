"""Photos de test pour l'analyse visuelle (étape 2).

Nous n'avons pas de photos de terrain : on prend des photos sous licence libre sur
Wikimedia Commons (auteur et licence notés dans data/photos_test/SOURCES.md), puis on
fabrique des versions dégradées (floue, sombre, recadrée) pour tester la demande de
précision. Les photos ne sont pas versionnées : relancer ce script pour les obtenir.

Usage : python scripts/fetch_test_photos.py
"""
import json
import re
import urllib.parse
import urllib.request

from PIL import Image, ImageEnhance, ImageFilter

from maintidoc.config import PROJECT_ROOT

OUT = PROJECT_ROOT / "data" / "photos_test"
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "maintidoc-test-photos/1.0"}
PHOTOS = {  # nom local -> fichier Wikimedia Commons
    "pompe_centrifuge": "File:Warman centrifugal pump.jpg",
    "pompe_moteur": "File:KSB 09 Etanorm mit Motor und Frequenzumrichter.jpg",
    "compresseur_vis": "File:Rotary-screw air compressor equipped with a CFC based "
                       "refrigerated compressed air dryer.jpg",          # schéma annoté
    "manometres": "File:Pressure gauges.jpg",
}


def info(title: str) -> dict:
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": title,
                                "prop": "imageinfo", "iiprop": "url|extmetadata",
                                "iiurlwidth": 1024})
    with urllib.request.urlopen(urllib.request.Request(f"{API}?{q}", headers=UA)) as r:
        page = next(iter(json.load(r)["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    meta = ii.get("extmetadata", {})
    clean = lambda k: re.sub(r"<[^>]+>", "", meta.get(k, {}).get("value", "?")).strip()
    return {"url": ii.get("thumburl") or ii["url"], "page": ii["descriptionurl"],
            "author": clean("Artist"), "license": clean("LicenseShortName")}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = ["# Photos de test (Wikimedia Commons)", "",
            "| Fichier | Auteur | Licence | Page d'origine |", "|---|---|---|---|"]
    for name, title in PHOTOS.items():
        i = info(title)
        path = OUT / f"{name}.jpg"
        with urllib.request.urlopen(urllib.request.Request(i["url"], headers=UA)) as r:
            path.write_bytes(r.read())
        rows.append(f"| {path.name} | {i['author']} | {i['license']} | {i['page']} |")
        print("ok", path.name, i["license"])
    # versions dégradées : elles doivent déclencher une demande de précision
    src = Image.open(OUT / "pompe_centrifuge.jpg").convert("RGB")
    src.filter(ImageFilter.GaussianBlur(12)).save(OUT / "degradee_floue.jpg")
    ImageEnhance.Brightness(src).enhance(0.12).save(OUT / "degradee_sombre.jpg")
    w, h = src.size
    src.crop((int(w * .45), int(h * .45), int(w * .6), int(h * .6))).save(OUT / "degradee_recadree.jpg")
    rows += ["", "Versions dégradées (fabriquées à partir de pompe_centrifuge.jpg) : "
             "degradee_floue.jpg, degradee_sombre.jpg, degradee_recadree.jpg."]
    (OUT / "SOURCES.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("Sources :", OUT / "SOURCES.md")


if __name__ == "__main__":
    main()
