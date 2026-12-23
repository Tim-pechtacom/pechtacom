#!/usr/bin/env python3
"""Génère la nouvelle version du site Pech'tacom.

Usage :
  python3 refonte/build.py            -> construit la version d'aperçu dans /v2 (non indexée)
  python3 refonte/build.py --racine   -> construit les pages pour la racine du site (mise en ligne)

Les textes sont dans contenu.py, les photos et vidéos dans medias.json.
"""
import json, os, sys, html, shutil
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path.insert(0, str(ICI))
import contenu as C

EN_LIGNE = "--racine" in sys.argv
BASE = "" if EN_LIGNE else "/v2"
SORTIE = RACINE / ("site-v2-racine" if EN_LIGNE else "v2")
CLOUD = "https://res.cloudinary.com/deteat3at"
MEDIAS = json.load(open(ICI / "medias.json"))
e = html.escape


def img_url(pid, ext, w, kind="image"):
    if kind == "video":
        return f"{CLOUD}/video/upload/so_0,f_auto,q_auto,w_{w}/{pid}.jpg"
    return f"{CLOUD}/image/upload/f_auto,q_auto,w_{w}/{pid}.{ext}"


def srcset(pid, ext, widths=(480, 800, 1200, 1600), kind="image"):
    return ", ".join(f"{img_url(pid, ext, w, kind)} {w}w" for w in widths)


def video_src(pid, codec, w=1080):
    ext = "webm" if codec == "vp9" else "mp4"
    return f"{CLOUD}/video/upload/q_auto,vc_{codec},w_{w}/{pid}.{ext}"


def lien(chemin):
    return f"{BASE}{chemin}"


def page(titre, description, corps, *, chemin, classe="", cta=True, accueil=False):
    robots = '' if EN_LIGNE else '\n  <meta name="robots" content="noindex, nofollow">'
    loader = LOADER if accueil else ""
    barre = "" if not cta else f'''
<div class="cta-mobile"><a class="btn" href="{lien('/devis/')}">Demander un devis</a></div>'''
    nav_actif = lambda p: ' aria-current="page"' if chemin.startswith(p) else ''
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="only light">{robots}
  <title>{e(titre)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="icon" href="/assets/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;700&display=swap">
  <link rel="preload" href="{lien('/assets/fonts/mazzard-semibold.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{lien('/assets/site.css')}">
</head>
<body class="{classe}">{loader}
<a class="evitement" href="#contenu">Aller au contenu</a>
<header class="entete">
  <a class="logo" href="{lien('/')}"><img src="/assets/LOGO COULEURS.png" alt="Pech'tacom, retour à l'accueil" width="120" height="60"></a>
  <nav aria-label="Menu principal">
    <a href="{lien('/projets/')}"{nav_actif(BASE + '/projets/')}>Projets</a>
    <a href="{lien('/equipe/')}"{nav_actif(BASE + '/equipe/')}>L'équipe</a>
    <a class="btn btn-entete" href="{lien('/devis/')}">Demander un devis</a>
  </nav>
</header>
<main id="contenu">
{corps}
</main>
{PIED}{barre}
<script src="{lien('/assets/site.js')}" defer></script>
</body>
</html>
'''


PIED = f'''<footer class="pied">
  <div class="pied-in">
    <img src="/assets/LOGO COULEURS.png" alt="Pech'tacom" width="110" height="55">
    <p>Photo, vidéo et graphisme à Strasbourg et dans le Bas-Rhin.</p>
    <p><a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a></p>
    <ul class="reseaux">{''.join(f'<li><a href="{u}" rel="noopener" target="_blank">{n}</a></li>' for n, u in C.RESEAUX)}</ul>
    <p class="petit">© 2026 Pech'tacom</p>
  </div>
</footer>'''

# Écran d'ouverture : même logo animé que le site actuel, sur mobile, une fois par visite.
LOADER = '''
<div class="loader" id="loader" aria-hidden="true"><video id="loader-vid" muted playsinline preload="none"></video><img id="loader-fin" alt=""></div>
<script>
(function () {
  var l = document.getElementById('loader'), v = document.getElementById('loader-vid'), fin = document.getElementById('loader-fin');
  var done = false, started = false, seen = false;
  try { seen = sessionStorage.getItem('pt-intro') === '1'; } catch (e) {}
  if (!matchMedia('(max-width: 768px)').matches || seen || matchMedia('(prefers-reduced-motion: reduce)').matches) { l.remove(); return; }
  try { sessionStorage.setItem('pt-intro', '1'); } catch (e) {}
  function hide() { if (done) return; done = true; l.classList.add('hide'); document.documentElement.style.overflow = ''; setTimeout(function () { l.remove(); }, 600); }
  function fallback() { if (started || done) return; started = true; try { v.pause(); } catch (e) {} v.innerHTML = ''; v.remove();
    fin.onload = function () { fin.style.display = 'block'; setTimeout(hide, 1200); }; fin.onerror = hide; fin.src = '/assets/intro/intro-mobile-fin.jpg'; }
  l.classList.add('show'); document.documentElement.style.overflow = 'hidden';
  v.muted = true; v.defaultMuted = true; v.playsInline = true; v.defaultPlaybackRate = 2;
  v.innerHTML = '<source src="/assets/intro/intro-mobile.webm" type="video/webm"><source src="/assets/intro/intro-mobile.mp4" type="video/mp4">';
  v.addEventListener('playing', function () { started = true; v.playbackRate = 2; });
  v.addEventListener('ended', function () { setTimeout(hide, 200); });
  v.load(); var p = v.play(); if (p && p.catch) p.catch(function (e) { if (e && e.name === 'NotAllowedError') fallback(); });
  setTimeout(fallback, 2500); l.addEventListener('click', hide); setTimeout(hide, 7000);
})();
</script>'''


def projet_vignette(slug, tailles="(max-width: 768px) 100vw, 50vw", niveau="h3"):
    p, m = C.PROJETS[slug], MEDIAS[slug]
    return f'''<li class="vignette" data-cats="{' '.join(p['cats'])}">
  <a href="{lien(f'/projets/{slug}/')}">
    <img src="{img_url(m['cover_id'], m['cover_ext'], 800)}" srcset="{srcset(m['cover_id'], m['cover_ext'])}" sizes="{tailles}" alt="" loading="lazy" width="800" height="600">
    <{niveau}>{e(p['court'])}</{niveau}>
    <p>{e(p['resume'])}</p>
  </a>
</li>'''


def accueil():
    une = MEDIAS["virtual-room"]
    imgs = f'<img src="{img_url(une["cover_id"], une["cover_ext"], 1000)}" srcset="{srcset(une["cover_id"], une["cover_ext"], (600, 1000, 1400))}" sizes="(max-width: 768px) 92vw, 45vw" alt="Joueuse en réalité virtuelle, photo du projet Virtual Room" width="1000" height="1000" fetchpriority="high">'
    services = [
        ("Photo", "Vos locaux, vos produits, votre équipe et vos événements, photographiés pour votre site et vos publications.", "bomb-squad"),
        ("Vidéo et drone", "Vidéos courtes au format des réseaux sociaux, vidéos de présentation et images aériennes.", "pompiers-innenheim"),
        ("Contenu pour les réseaux sociaux", "Des publications régulières, avec des photos et des visuels qui vous ressemblent.", "restaurant-mandala"),
        ("Graphisme", "Logo, affiches, flyers et cartes de visite, dans les couleurs de votre marque.", "association-innenheim"),
    ]
    etapes = [
        ("On en parle", "Vous répondez à 4 questions en ligne. Tim ou Chloé vous rappelle ou vous écrit sous 48 h pour préciser votre besoin."),
        ("Vous recevez le devis", "Un devis gratuit, sans engagement, avec le planning. L'acompte de 30 % n'est demandé qu'après votre accord."),
        ("On crée", "Prise de vues, tournage, montage ou création graphique, chez vous ou en studio."),
        ("Vous publiez", "Vous recevez des fichiers prêts pour votre site et vos réseaux. Ils vous appartiennent."),
    ]
    corps = f'''
<section class="hero">
  <div class="hero-texte">
    <h1>Votre site et vos réseaux manquent d'images qui vous ressemblent&nbsp;? On vient les créer chez vous.</h1>
    <p class="chapo">Photo, vidéo et graphisme pour les entreprises, associations et particuliers de Strasbourg et du Bas-Rhin. Devis gratuit, réponse sous 48&nbsp;h.</p>
    <p class="actions"><a class="btn" href="{lien('/devis/')}">Demander un devis</a> <a class="lien-simple" href="{lien('/projets/')}">Voir nos projets</a></p>
  </div>
  <figure class="hero-image">{imgs}<figcaption>Projet <a href="{lien('/projets/virtual-room/')}">Virtual Room</a>, Strasbourg</figcaption></figure>
</section>

<section class="bloc" aria-labelledby="t-projets">
  <h2 id="t-projets">Des projets réalisés pour des clients d'ici</h2>
  <ul class="vignettes">{''.join(projet_vignette(s) for s in C.ACCUEIL)}</ul>
  <p><a class="lien-simple" href="{lien('/projets/')}">Voir les {len(C.ORDRE)} projets</a></p>
</section>

<section class="bloc bloc-beige" aria-labelledby="t-services">
  <h2 id="t-services">Ce que nous faisons</h2>
  <dl class="services">{''.join(f'<div><dt>{e(t)}</dt><dd>{e(d)} <a href="{lien(f"/projets/{s}/")}">Exemple&nbsp;: {e(C.PROJETS[s]["court"])}</a></dd></div>' for t, d, s in services)}</dl>
</section>

<section class="bloc" aria-labelledby="t-etapes">
  <h2 id="t-etapes">Comment se passe un projet</h2>
  <ol class="etapes">{''.join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in etapes)}</ol>
</section>

<section class="bloc bloc-beige equipe-court" aria-labelledby="t-equipe">
  <h2 id="t-equipe">Tim et Chloé répondent eux-mêmes à vos messages</h2>
  <ul class="duo">{''.join(f'<li><img src="{m["photo"]}" alt="Portrait de {m["nom"]}" loading="lazy" width="400" height="500"><p><strong>{m["nom"]}</strong>, {m["role"].lower()}</p></li>' for m in C.EQUIPE)}</ul>
  <p><a class="lien-simple" href="{lien('/equipe/')}">En savoir plus sur nous</a></p>
</section>

{fin_de_page("Un projet pour votre site ou vos réseaux ?")}'''
    return page("Pech'tacom · Photo, vidéo et graphisme à Strasbourg",
                "Photos, vidéos et visuels pour le site et les réseaux sociaux des entreprises, associations et particuliers de Strasbourg et du Bas-Rhin.",
                corps, chemin=BASE + "/", classe="p-accueil", accueil=True)


def fin_de_page(titre):
    return f'''<section class="fin">
  <h2>{e(titre)}</h2>
  <p>Répondez à 4 questions, on vous envoie un devis gratuit.</p>
  <p><a class="btn" href="{lien('/devis/')}">Demander un devis</a></p>
  <p class="petit">Vous préférez écrire&nbsp;? <a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a></p>
</section>'''


def projets():
    filtres = '<button type="button" class="filtre" aria-pressed="true" data-filtre="tout">Tous</button>' + "".join(
        f'<button type="button" class="filtre" aria-pressed="false" data-filtre="{c}">{e(l)}</button>' for c, l in C.FILTRES)
    corps = f'''
<section class="bloc tete">
  <h1>Nos projets</h1>
  <p class="chapo">Des photos, des vidéos et des visuels faits pour des clients de Strasbourg et des environs. Chaque projet montre le vrai résultat livré.</p>
  <div class="filtres" role="group" aria-label="Filtrer les projets">{filtres}</div>
  <ul class="vignettes" id="liste-projets">{''.join(projet_vignette(s, niveau="h2") for s in C.ORDRE)}</ul>
  <p class="vide" hidden>Aucun projet dans cette catégorie pour l'instant.</p>
</section>
{fin_de_page("Votre projet pourrait être le suivant")}'''
    return page("Nos projets · Pech'tacom", "Projets photo, vidéo, réseaux sociaux et graphisme réalisés par Pech'tacom.",
                corps, chemin=BASE + "/projets/", classe="p-projets")


def galerie(slug):
    p, m = C.PROJETS[slug], MEDIAS[slug]
    items = m["media"][1:] if m["media"] and m["media"][0]["id"] == m["hero_id"] and len(m["media"]) > 1 else m["media"]
    out, n = [], len(items)
    for i, it in enumerate(items, 1):
        r = it["r"]
        alt = f"{p['court']}, {'vidéo' if it['kind'] == 'video' else 'photo'} {i} sur {n}"
        if it["kind"] == "video":
            out.append(f'''<li style="--r:{r}"><button type="button" class="media media-video" data-type="video" data-webm="{video_src(it['id'], 'vp9')}" data-mp4="{video_src(it['id'], 'h264')}" aria-label="Lire la vidéo {i} sur {n}">
  <img src="{img_url(it['id'], 'jpg', 600, 'video')}" srcset="{srcset(it['id'], 'jpg', (400, 800), 'video')}" sizes="(max-width: 768px) 60vw, 25vw" alt="" loading="lazy"><span class="lecture" aria-hidden="true"></span></button></li>''')
        else:
            out.append(f'''<li style="--r:{r}"><button type="button" class="media" data-type="image" data-src="{img_url(it['id'], it['ext'], 2000)}" aria-label="Agrandir : {e(alt)}">
  <img src="{img_url(it['id'], it['ext'], 800)}" srcset="{srcset(it['id'], it['ext'])}" sizes="(max-width: 768px) 70vw, 35vw" alt="{e(alt)}" loading="lazy"></button></li>''')
    return "".join(out)


def projet(slug, suivant):
    p, m = C.PROJETS[slug], MEDIAS[slug]
    infos = [("Prestations", ", ".join(p["services"])), ("Client", p["client"]), ("Année", p.get("mois") or p["annee"])]
    if p.get("lieu"):
        infos.insert(2, ("Lieu", p["lieu"]))
    corps = f'''
<article class="projet">
  <header class="projet-tete">
    <p class="retour"><a class="lien-simple" href="{lien('/projets/')}">Tous les projets</a></p>
    <h1>{e(p['titre'])}</h1>
    <p class="chapo">{e(p['resume'])}</p>
  </header>
  <figure class="projet-une"><img src="{img_url(m['hero_id'], m['hero_ext'], 1600)}" srcset="{srcset(m['hero_id'], m['hero_ext'], (800, 1200, 1600, 2400))}" sizes="100vw" alt="Photo principale du projet {e(p['court'])}" width="1600" height="1000"></figure>
  <div class="projet-corps">
    <dl class="infos">{''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in infos)}</dl>
    <div class="texte">{''.join(f'<p>{e(t)}</p>' for t in p['texte'])}</div>
  </div>
  <section aria-labelledby="t-galerie" class="projet-galerie">
    <h2 id="t-galerie">Ce que nous avons livré</h2>
    <ul class="galerie">{galerie(slug)}</ul>
  </section>
  <p class="suivant">Projet suivant&nbsp;: <a href="{lien(f'/projets/{suivant}/')}">{e(C.PROJETS[suivant]['court'])}</a></p>
</article>
{fin_de_page("Un projet comme celui-ci ?")}
<dialog class="visionneuse" id="visionneuse" aria-label="Visionneuse">
  <div class="v-media"></div>
  <button type="button" class="v-btn v-fermer" aria-label="Fermer">✕</button>
  <button type="button" class="v-btn v-prec" aria-label="Précédent">‹</button>
  <button type="button" class="v-btn v-suiv" aria-label="Suivant">›</button>
  <p class="v-compteur" aria-live="polite"></p>
</dialog>'''
    return page(f"{p['titre']} · Pech'tacom", p["resume"], corps, chemin=BASE + "/projets/", classe="p-projet")


def equipe():
    corps = f'''
<section class="bloc tete">
  <h1>Pech'tacom, c'est Tim et Chloé</h1>
  <p class="chapo">Deux personnes, basées à Strasbourg, qui font elles-mêmes tout le travail&nbsp;: du premier échange à la livraison des fichiers.</p>
  <ul class="portraits">{''.join(f'<li><img src="{m["photo"]}" alt="Portrait de {m["nom"]}" width="400" height="500"><h2>{m["nom"]}</h2><p class="role">{e(m["role"])}</p><p>{e(m["bio"])}</p></li>' for m in C.EQUIPE)}</ul>
</section>
<section class="bloc bloc-beige" aria-labelledby="t-faq">
  <h2 id="t-faq">Vos questions</h2>
  <div class="faq">{''.join(f'<details><summary>{e(q)}</summary><p>{e(r)}</p></details>' for q, r in C.FAQ)}</div>
</section>
{fin_de_page("On travaille ensemble ?")}'''
    return page("L'équipe · Pech'tacom", "Tim, photographe et vidéaste, et Chloé, directrice artistique : l'équipe de Pech'tacom à Strasbourg.",
                corps, chemin=BASE + "/equipe/", classe="p-equipe")


def devis():
    etapes = [
        ("besoin", "De quoi avez-vous besoin ?", ["Des photos", "Des vidéos", "Des photos et des vidéos", "Du contenu régulier pour mes réseaux", "Un logo, une affiche ou un flyer", "Autre chose"]),
        ("support", "Où seront utilisées ces images ?", ["Sur mon site internet", "Sur mes réseaux sociaux", "Sur les deux", "Sur un support imprimé ou un événement"]),
        ("profil", "Vous êtes…", ["Une entreprise ou un commerce", "Une association", "Un particulier"]),
        ("delai", "Pour quand ?", ["Ce mois-ci", "Dans 1 à 3 mois", "Pas de date précise"]),
    ]
    total = len(etapes) + 1
    html_etapes = "".join(f'''
  <fieldset class="etape" data-etape="{i}"{'' if i == 1 else ' hidden'}>
    <legend><span class="compteur">Étape {i} sur {total}</span>{e(q)}</legend>
    <div class="choix">{''.join(f'<label><input type="radio" name="{nom}" value="{e(o)}" required><span>{e(o)}</span></label>' for o in opts)}</div>
    {'' if i == 1 else '<button type="button" class="retour-etape lien-simple">Étape précédente</button>'}
  </fieldset>''' for i, (nom, q, opts) in enumerate(etapes, 1))
    corps = f'''
<section class="bloc devis">
  <h1>Demander un devis</h1>
  <p class="chapo">4 questions en un clic, puis vos coordonnées. Devis gratuit et sans engagement.</p>
  <div class="progression" aria-hidden="true"><span style="width:{100/total:.0f}%"></span></div>
  <form id="form-devis" novalidate>
    <input type="hidden" name="access_key" value="c65cbc5b-dbaa-4faa-9e58-1771724d14b2">
    <input type="hidden" name="subject" value="Demande de devis depuis le site">
    <input type="checkbox" name="botcheck" class="piege" tabindex="-1" autocomplete="off">{html_etapes}
  <fieldset class="etape" data-etape="{total}" hidden>
    <legend><span class="compteur">Étape {total} sur {total}</span>Où peut-on vous envoyer le devis&nbsp;?</legend>
    <p class="aide">Nous utilisons ces informations seulement pour vous répondre.</p>
    <label class="champ">Téléphone ou e-mail
      <input type="text" name="contact" id="contact" autocomplete="email" inputmode="email" required aria-describedby="contact-aide contact-erreur" placeholder="07 54 54 38 12 ou prenom@exemple.fr">
    </label>
    <p class="aide" id="contact-aide">Un numéro français (07 54 54 38 12 ou +33 7 54 54 38 12) ou une adresse e-mail.</p>
    <p class="erreur" id="contact-erreur" hidden></p>
    <label class="champ">Votre prénom <span class="facultatif">(facultatif)</span>
      <input type="text" name="prenom" autocomplete="given-name">
    </label>
    <label class="champ">Un mot sur votre projet <span class="facultatif">(facultatif)</span>
      <textarea name="message" rows="3"></textarea>
    </label>
    <button type="submit" class="btn">Recevoir mon devis</button>
    <button type="button" class="retour-etape lien-simple">Étape précédente</button>
    <p class="erreur" id="envoi-erreur" role="alert" hidden></p>
  </fieldset>
  </form>
  <div class="merci" id="merci" hidden tabindex="-1">
    <h2>Demande envoyée</h2>
    <p>Merci. Tim ou Chloé vous répond sous 48&nbsp;h, au téléphone ou par e-mail selon ce que vous avez indiqué.</p>
    <p>En attendant, vous pouvez <a href="{lien('/projets/')}">regarder nos projets</a>.</p>
  </div>
  <p class="petit alternative">Vous préférez écrire directement&nbsp;? <a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a></p>
</section>'''
    return page("Demander un devis · Pech'tacom", "Demandez un devis gratuit pour vos photos, vidéos ou visuels en répondant à 4 questions.",
                corps, chemin=BASE + "/devis/", classe="p-devis", cta=False)


def ecrire(chemin, contenu):
    f = SORTIE / chemin
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(contenu)


def main():
    for d in ("projets", "equipe", "devis"):
        shutil.rmtree(SORTIE / d, ignore_errors=True)
    ecrire("index.html", accueil())
    ecrire("projets/index.html", projets())
    for i, s in enumerate(C.ORDRE):
        ecrire(f"projets/{s}/index.html", projet(s, C.ORDRE[(i + 1) % len(C.ORDRE)]))
    ecrire("equipe/index.html", equipe())
    ecrire("devis/index.html", devis())
    (SORTIE / "assets").mkdir(exist_ok=True)
    for f in ("site.css", "site.js"):
        shutil.copy(ICI / f, SORTIE / "assets" / f)
    shutil.copytree(ICI / "fonts", SORTIE / "assets" / "fonts", dirs_exist_ok=True)
    print("Pages générées dans", SORTIE)


if __name__ == "__main__":
    main()
