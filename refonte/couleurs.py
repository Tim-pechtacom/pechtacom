#!/usr/bin/env python3
"""Relève les deux couleurs (haut et bas) de chaque photo des galeries, pour l'écran « zoom sur les projets ».

Pendant qu'une photo charge, sa case affiche un dégradé de ses propres couleurs au lieu d'une case vide.
À relancer seulement après avoir ajouté des photos dans medias.json : python3 couleurs.py
Les couleurs sont gardées dans couleurs.json ; les photos déjà relevées ne sont pas redemandées.
"""
import json, struct, urllib.request, zlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
CLOUD = "https://res.cloudinary.com/deteat3at/image/upload"


def lire_png(donnees):
    """Lecteur PNG minimal (8 bits) : renvoie la liste des lignes de pixels (r, g, b)."""
    assert donnees[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, palette = 8, b"", None
    while pos < len(donnees):
        n, genre = struct.unpack(">I4s", donnees[pos:pos + 8])
        corps = donnees[pos + 8:pos + 8 + n]
        if genre == b"IHDR":
            l, h, prof, type_c = struct.unpack(">IIBB", corps[:10])
        elif genre == b"PLTE":
            palette = [tuple(corps[i:i + 3]) for i in range(0, len(corps), 3)]
        elif genre == b"IDAT":
            idat += corps
        pos += 12 + n
    canaux = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[type_c]
    assert prof == 8 or type_c in (0, 3), "profondeur non prise en charge"
    # Les petites images à palette peuvent être codées sur 1, 2 ou 4 bits par pixel.
    brut, larg = zlib.decompress(idat), (l * canaux * prof + 7) // 8
    canaux_f = max(1, canaux * prof // 8)
    lignes, prec = [], bytearray(larg)
    for y in range(h):
        filtre, ligne = brut[y * (larg + 1)], bytearray(brut[y * (larg + 1) + 1:(y + 1) * (larg + 1)])
        for i in range(larg):
            a = ligne[i - canaux_f] if i >= canaux_f else 0
            b, c = prec[i], (prec[i - canaux_f] if i >= canaux_f else 0)
            if filtre == 1: ligne[i] = (ligne[i] + a) & 255
            elif filtre == 2: ligne[i] = (ligne[i] + b) & 255
            elif filtre == 3: ligne[i] = (ligne[i] + (a + b) // 2) & 255
            elif filtre == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                ligne[i] = (ligne[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prec = ligne
        px = []
        if prof < 8:
            ligne = bytearray((ligne[(x * prof) // 8] >> (8 - prof - (x * prof) % 8)) & ((1 << prof) - 1) for x in range(l))
            if type_c == 0:
                ligne = bytearray(v * 255 // ((1 << prof) - 1) for v in ligne)
        for x in range(l):
            v = ligne[x * canaux:(x + 1) * canaux]
            px.append(palette[v[0]] if type_c == 3 else (v[0],) * 3 if type_c in (0, 4) else tuple(v[:3]))
        lignes.append(px)
    return lignes


def main():
    medias = json.load(open(ICI / "medias.json"))
    fichier = ICI / "couleurs.json"
    couleurs = json.load(open(fichier)) if fichier.exists() else {}
    for slug, m in medias.items():
        for it in m["media"]:
            if it["kind"] != "image" or it["id"] in couleurs:
                continue
            url = f"{CLOUD}/f_png,w_1,h_2,c_scale/{it['id']}.{it['ext']}"
            with urllib.request.urlopen(url, timeout=30) as r:
                lignes = lire_png(r.read())
            couleurs[it["id"]] = ["#%02x%02x%02x" % lignes[0][0], "#%02x%02x%02x" % lignes[-1][0]]
            print(slug, it["id"], couleurs[it["id"]])
    json.dump(couleurs, open(fichier, "w"), indent=1, sort_keys=True)
    print(len(couleurs), "photos relevées")


if __name__ == "__main__":
    main()
