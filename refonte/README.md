# Refonte du site Pech'tacom

- `contenu.py` : tous les textes (projets, équipe, questions fréquentes). À modifier librement.
- `medias.json` : les liens des photos et vidéos de chaque projet, repris du site actuel.
- `couleurs.json` : deux couleurs par photo, affichées pendant son chargement dans l'écran « Nos projets ».
  Après avoir ajouté des photos dans `medias.json`, lancer `python3 refonte/couleurs.py` (seules les nouvelles sont relevées).
- `site.css`, `site.js` : style et comportements.
- `fonts/` : Mazzard (titres) et Nunito (texte, en attendant All Round Gothic), hébergées sur le site.
- `logos/` : logo rond en dégradé (en-tête) et logo blanc (pied de page), tirés de la charte.
- `equipe/` : portraits de Tim et Chloé allégés pour le web.
- `build.py` : génère les pages. La vidéo de l'accueil se règle en haut du fichier (`HERO_VIDEO`, `HERO_EXTRAIT`).

Aperçu : `python3 refonte/build.py` écrit les pages dans `/v2` (non indexées par Google).

Ancienne version : le site d'avant la refonte est sauvegardé sous l'étiquette git `site-v1`.
Pour le remettre en ligne tel quel : `git checkout site-v1 -- .` puis commit et push.
