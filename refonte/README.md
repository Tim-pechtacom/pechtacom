# Site Pech'tacom : le générateur

- `contenu.py` : tous les textes (projets, équipe, questions fréquentes). À modifier librement.
- `medias.json` : les liens des photos et vidéos de chaque projet, repris du site actuel.
- `couleurs.json` : deux couleurs par photo, affichées pendant son chargement dans l'écran « Nos projets ».
  Après avoir ajouté des photos dans `medias.json`, lancer `python3 refonte/couleurs.py` (seules les nouvelles sont relevées).
- `site.css`, `site.js` : style et comportements.
- `fonts/` : Mazzard (titres) et Nunito (texte, en attendant All Round Gothic), hébergées sur le site.
- `logos/` : logo rond en dégradé (en-tête) et logo blanc (pied de page), tirés de la charte.
- `equipe/` : portraits de Tim et Chloé allégés pour le web.
- `prestations/` : images des pages Site web et Graphisme (grande image et petite version `icone-…`). Les textes des quatre pages sont dans `contenu.py`, bloc `PRESTATIONS`.
- `build.py` : génère les pages. La vidéo de l'accueil se règle en haut du fichier (`HERO_VIDEO`, `HERO_EXTRAIT`).

- `partage/` : image affichée quand on partage le site (1200 × 630) et icône pour iPhone.
- `contenu.py`, bloc `LEGAL` : mentions légales. Une ligne vide n'est pas affichée.

## Mettre à jour le site

1. Modifier `contenu.py`, `site.css` ou `site.js`. Ne pas modifier les pages générées : elles sont réécrites.
2. Aperçu : `python3 refonte/build.py` écrit les pages dans `/v2` (non indexées par Google).
3. Site public : `python3 refonte/build.py --racine`, puis commit et push. Cette commande refait aussi le sitemap,
   le robots.txt, la page 404 et les redirections des anciennes adresses.

## Ancienne version (V1)

Le site d'avant la refonte est gardé en entier dans la branche git `V1` (et sous l'étiquette `site-v1`). Il n'est plus en ligne.
Pour le remettre en ligne tel quel : supprimer les fichiers du nouveau site (`git rm -r .`), puis `git checkout V1 -- .`, commit et push.
