"""Contrôle de qualité d'une photo AVANT le VLM (rapide, déterministe).

- netteté : variance du laplacien (une photo floue a peu de contours nets) ;
- luminosité : moyenne des niveaux de gris (0 = noir, 255 = blanc) ;
- taille : une image minuscule ne montre pas assez de détails.
Seuils mesurés sur data/photos_test : photos nettes 900 à 9600, version floue 2.7 ;
luminosité des photos normales 88 à 230, version sombre 10.
"""
import numpy as np
from PIL import Image

MIN_SHARPNESS = 60.0
MIN_BRIGHTNESS = 35.0
MAX_BRIGHTNESS = 245.0
MIN_SIDE = 200


def measure(path: str) -> dict:
    img = Image.open(path)
    w, h = img.size
    g = img.convert("L")
    g.thumbnail((512, 512))                  # même échelle pour toutes les photos
    a = np.asarray(g, dtype=float)
    lap = (a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:] - 4 * a[1:-1, 1:-1])
    return {"sharpness": float(lap.var()), "brightness": float(a.mean()), "width": w, "height": h}


def problems(m: dict) -> list[str]:
    """Liste des défauts (vide si la photo est exploitable)."""
    out = []
    if min(m["width"], m["height"]) < MIN_SIDE:
        out.append("la photo est trop petite")
    if m["brightness"] < MIN_BRIGHTNESS:     # une photo sombre a peu de contraste :
        out.append("la photo est trop sombre")   # le test de netteté n'a alors pas de sens
    elif m["sharpness"] < MIN_SHARPNESS:
        out.append("la photo est floue")
    elif m["brightness"] > MAX_BRIGHTNESS:
        out.append("la photo est surexposée")
    return out
