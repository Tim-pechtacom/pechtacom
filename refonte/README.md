# Refonte du site Pech'tacom

- `contenu.py` : tous les textes (projets, équipe, questions fréquentes). À modifier librement.
- `medias.json` : les liens des photos et vidéos de chaque projet, repris du site actuel.
- `site.css`, `site.js`, `fonts/` : style et comportements.
- `build.py` : génère les pages.

Aperçu : `python3 refonte/build.py` écrit les pages dans `/v2` (non indexées par Google).

Ancienne version : le site d'avant la refonte est sauvegardé sous l'étiquette git `site-v1`.
Pour le remettre en ligne tel quel : `git checkout site-v1 -- .` puis commit et push.
