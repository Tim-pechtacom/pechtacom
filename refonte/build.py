#!/usr/bin/env python3
"""Génère la nouvelle version du site Pech'tacom.

Usage :
  python3 refonte/build.py            -> aperçu dans /v2 (non indexé)
  python3 refonte/build.py --racine   -> pages prêtes pour la racine du site (mise en ligne)

Les textes sont dans contenu.py, les photos et vidéos dans medias.json.
"""
import json, sys, html, shutil, datetime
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
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
_d = datetime.date.today()
MAJ = f"{_d.day} {MOIS[_d.month - 1]} {_d.year}"
e = html.escape

# Vidéo du grand visuel d'accueil : un extrait de 14 s du reportage CROEC.
HERO_VIDEO = "v1792256439/CROEC_Golf_wzqjvg"
HERO_EXTRAIT = "so_8,du_10,ac_none"


def img_url(pid, ext, w, kind="image", extra=""):
    t = f"{extra}," if extra else ""
    if kind == "video":
        return f"{CLOUD}/video/upload/{t}so_0,f_auto,q_auto,w_{w}/{pid}.jpg"
    return f"{CLOUD}/image/upload/{t}f_auto,q_auto,w_{w}/{pid}.{ext}"


def srcset(pid, ext, widths=(480, 800, 1200, 1600), kind="image", extra=""):
    return ", ".join(f"{img_url(pid, ext, w, kind, extra)} {w}w" for w in widths)


def video_src(pid, codec, w=1080, extra=""):
    ext = "webm" if codec == "vp9" else "mp4"
    t = f"{extra}," if extra else ""
    q = "q_auto:eco" if extra else "q_auto"
    return f"{CLOUD}/video/upload/{t}{q},vc_{codec},w_{w}/{pid}.{ext}"


def lien(chemin):
    return f"{BASE}{chemin}"


def cover(slug, w=800, extra=""):
    m = MEDIAS[slug]
    return img_url(m["cover_id"], m["cover_ext"], w, extra=extra)


def cover_srcset(slug, widths=(480, 800, 1200), extra=""):
    m = MEDIAS[slug]
    return srcset(m["cover_id"], m["cover_ext"], widths, extra=extra)


# ---------- Icônes (traits simples, 24 px) ----------
ICONES = {
    "loupe": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    "lune": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" class="i-lune"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/></svg>',
    "soleil": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" class="i-soleil"><circle cx="12" cy="12" r="4.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M3 7h18M3 12h18M3 17h18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    "croix": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    "haut": '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "copier": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="8" y="8" width="12" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
}


# Script en tête de page, avant le premier affichage :
# thème choisi, arrivée des contenus dans l'ordre, écran « zoom sur les projets », sens de la transition.
TETE_JS = ("(function(h){h.classList.add('js');"
           "try{if(localStorage.getItem('pt-theme')==='sombre')h.dataset.theme='sombre'}catch(e){}"
           "if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;h.classList.add('arrivee');"
           "try{if(sessionStorage.getItem('pt-zoom')==='1'){sessionStorage.removeItem('pt-zoom');"
           "if(/\\/projets\\/$/.test(location.pathname))h.classList.add('zoom-actif')}}catch(e){}"
           "addEventListener('pagereveal',function(e){if(!e.viewTransition)return;h.classList.add('vt');"
           "var a=window.navigation&&navigation.activation;if(a&&a.navigationType==='traverse'){h.classList.add('retour');"
           "e.viewTransition.finished.then(function(){h.classList.remove('retour')})}})"
           "})(document.documentElement)")


def copier_email(classe=""):
    return (f'<span class="email {classe}"><a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a>'
            f'<button type="button" class="copier" data-copier="{C.CONTACT_EMAIL}">{ICONES["copier"]}<span>Copier</span></button></span>')


def page(titre, description, corps, *, chemin, classe="", cta=True, accueil=False, progression=False, sur_image=False):
    robots = '' if EN_LIGNE else '\n  <meta name="robots" content="noindex, nofollow">'
    loader = LOADER if accueil else ""
    barre = "" if not cta else f'''
<div class="cta-mobile"><a class="btn" href="{lien('/devis/')}">Demander un devis</a></div>'''
    actif = lambda p: ' aria-current="page"' if chemin.startswith(BASE + p) else ''
    prog = '<div class="progression-lecture" aria-hidden="true"><span></span></div>' if progression else ''
    sur_image = " entete-sur-image" if (accueil or sur_image) else ""
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="only light">{robots}
  <title>{e(titre)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="icon" href="/assets/favicon.ico">
  <link rel="preload" href="{lien('/assets/fonts/nunito.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{lien('/assets/fonts/mazzard-semibold.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{lien('/assets/site.css')}">
  <script>{TETE_JS}</script>
  <link rel="preconnect" href="{CLOUD}">
</head>
<body class="{classe}" data-base="{BASE}">{loader}{prog}
<a class="evitement" href="#contenu">Aller au contenu</a>
<header class="entete{sur_image}">
  <a class="logo" href="{lien('/')}"><img src="{lien('/assets/logos/logo-degrade.webp')}" alt="Pech'tacom, accueil" width="64" height="64"></a>
  <nav class="nav-principale" aria-label="Menu principal">
    <a href="{lien('/projets/')}" data-zoom{actif('/projets/')}>Projets</a>
    <a href="{lien('/equipe/')}"{actif('/equipe/')}>L'équipe</a>
  </nav>
  <div class="outils">
    <div class="recherche" role="search">
      <button type="button" class="icone btn-recherche" aria-expanded="false" aria-controls="zone-recherche" aria-label="Rechercher sur le site">{ICONES["loupe"]}</button>
      <div class="zone-recherche" id="zone-recherche" hidden>
        <span class="loupe-champ" aria-hidden="true">{ICONES["loupe"]}</span>
        <label class="sr" for="q">Rechercher un projet, un service ou une ville</label>
        <input id="q" type="search" placeholder="Projet, service, ville…" autocomplete="off" aria-describedby="aide-recherche">
        <button type="button" class="icone fermer-recherche" aria-label="Fermer la recherche">{ICONES["croix"]}</button>
        <p class="sr" id="aide-recherche">Les résultats s'affichent sous le champ pendant la saisie.</p>
        <ul class="resultats" aria-live="polite"></ul>
      </div>
    </div>
    <button type="button" class="icone btn-theme" aria-pressed="false" aria-label="Mode sombre">{ICONES["lune"]}{ICONES["soleil"]}</button>
    <a class="btn btn-entete" href="{lien('/devis/')}">Demander un devis</a>
    <button type="button" class="icone btn-menu" aria-expanded="false" aria-controls="menu-mobile" aria-label="Ouvrir le menu">{ICONES["menu"]}</button>
  </div>
</header>
<div class="menu-mobile" id="menu-mobile" hidden>
  <nav aria-label="Menu mobile">
    <a href="{lien('/')}">Accueil</a>
    <a href="{lien('/projets/')}" data-zoom>Projets</a>
    <a href="{lien('/equipe/')}">L'équipe</a>
    <a href="{lien('/devis/')}">Demander un devis</a>
  </nav>
  <button type="button" class="btn-theme btn-theme-texte" aria-pressed="false">{ICONES["lune"]}{ICONES["soleil"]}<span>Mode sombre</span></button>
  <p>{copier_email()}</p>
</div>
<main id="contenu">
{corps}
</main>
{pied()}{barre}
<a class="haut" href="#" aria-label="Revenir en haut de la page">{ICONES["haut"]}</a>
<p class="annonce sr" aria-live="polite"></p>
<script src="{lien('/assets/site.js')}" defer></script>
</body>
</html>
'''


def pied():
    return f'''<footer class="pied">
  <div class="pied-in">
    <div>
      <img src="{lien('/assets/logos/logo-blanc.webp')}" alt="Pech'tacom" width="140" height="78" loading="lazy">
      <p>Photo, vidéo et graphisme à Strasbourg et dans le Bas-Rhin.</p>
    </div>
    <div>
      <p class="pied-titre">Nous écrire</p>
      <p>{copier_email("email-clair")}</p>
      <ul class="reseaux">{''.join(f'<li><a href="{u}" rel="noopener" target="_blank">{n}</a></li>' for n, u in C.RESEAUX)}</ul>
    </div>
    <div>
      <p class="pied-titre">Le site</p>
      <ul class="liens-pied">
        <li><a href="{lien('/projets/')}" data-zoom>Projets</a></li>
        <li><a href="{lien('/equipe/')}">L'équipe</a></li>
        <li><a href="{lien('/devis/')}">Demander un devis</a></li>
      </ul>
    </div>
  </div>
  <p class="pied-bas">© 2026 Pech'tacom. Site mis à jour le {MAJ}. Ce site n'utilise pas de cookies de suivi.</p>
</footer>'''


# Écran d'ouverture : logo animé, sur mobile, une fois par visite.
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


def entree(n):
    """Ordre d'arrivée des éléments après une transition de page."""
    return f' data-entree style="--d:{n}"'


def vignette(slug, niveau="h3", n=0):
    p = C.PROJETS[slug]
    return f'''<li class="vignette" data-cats="{' '.join(p['cats'])}"{entree(n) if n else ''}>
  <a href="{lien(f'/projets/{slug}/')}">
    <span class="cadre attente"><img src="{cover(slug, 800, 'c_fill,ar_4:3,g_auto')}" srcset="{cover_srcset(slug, extra='c_fill,ar_4:3,g_auto')}" sizes="(max-width: 768px) 100vw, 50vw" alt="" loading="lazy" width="800" height="600"></span>
    <span class="vignette-texte"><{niveau}>{e(p['court'])}</{niveau}><span class="vignette-services">{e(', '.join(p['services']))}, {p['annee']}</span></span>
    <p>{e(p['resume'])}</p>
  </a>
</li>'''


def accueil():
    poster_d = f"{CLOUD}/video/upload/so_8,f_auto,q_auto,w_1600/{HERO_VIDEO}.jpg"
    poster_m = f"{CLOUD}/video/upload/so_8,c_fill,ar_9:16,g_center,f_auto,q_auto,w_720/{HERO_VIDEO}.jpg"
    mob = HERO_EXTRAIT + ",c_fill,ar_9:16,g_center"
    vid = {
        "dw": video_src(HERO_VIDEO, "vp9", 1280, HERO_EXTRAIT), "dm": video_src(HERO_VIDEO, "h264", 1280, HERO_EXTRAIT),
        "mw": video_src(HERO_VIDEO, "vp9", 540, mob), "mm": video_src(HERO_VIDEO, "h264", 540, mob),
    }
    clients = [s for s in C.ORDRE if s != "prestation-immobiliere"]
    defile = "".join(f'<li><a href="{lien(f"/projets/{s}/")}">{e(C.PROJETS[s]["court"])}</a></li>' for s in clients)
    cyl = [s for s in C.ORDRE if s != "prestation-immobiliere"]
    anneau = "".join(f'''<li style="--i:{i}"><a href="{lien(f'/projets/{s}/')}" data-nom="{e(C.PROJETS[s]['court'])}" data-resume="{e(C.PROJETS[s]['resume'])}">
      <img src="{cover(s, 520, 'c_fill,ar_3:4,g_auto')}" srcset="{cover_srcset(s, (320, 520, 800), 'c_fill,ar_3:4,g_auto')}" sizes="(max-width: 768px) 160px, 280px" alt="{e(C.PROJETS[s]['court'])}" loading="lazy" width="520" height="693" draggable="false"></a></li>'''
                     for i, s in enumerate(cyl))
    services = [
        ("Photo", "Vos locaux, vos produits, votre équipe et vos événements, photographiés pour votre site et vos publications.", "bomb-squad"),
        ("Vidéo et drone", "Vidéos courtes au format des réseaux sociaux, vidéos de présentation et images aériennes.", "pompiers-innenheim"),
        ("Réseaux sociaux", "Des publications régulières, avec des photos et des visuels qui vous ressemblent.", "restaurant-mandala"),
        ("Graphisme", "Logo, affiches, flyers et cartes de visite, dans les couleurs de votre marque.", "association-innenheim"),
    ]
    etapes = [
        ("On en parle", "Vous répondez à 4 questions en ligne. Tim ou Chloé vous rappelle ou vous écrit sous 48 h."),
        ("Vous recevez le devis", "Gratuit et sans engagement, avec le planning. L'acompte de 30 % vient seulement après votre accord."),
        ("On crée", "Prise de vues, tournage, montage ou création graphique, chez vous ou en extérieur."),
        ("Vous publiez", "Des fichiers prêts pour votre site et vos réseaux. Ils vous appartiennent."),
    ]
    corps = f'''
<section class="hero-moderne" aria-labelledby="t-hero">
  <picture class="hero-fond"><source media="(max-width: 768px)" srcset="{poster_m}"><img src="{poster_d}" alt="" width="1600" height="900" fetchpriority="high"></picture>
  <video class="hero-video" muted playsinline loop preload="none" aria-hidden="true" tabindex="-1"
    data-webm="{vid['dw']}" data-mp4="{vid['dm']}" data-webm-mobile="{vid['mw']}" data-mp4-mobile="{vid['mm']}"></video>
  <div class="hero-voile" aria-hidden="true"></div>
  <div class="hero-haut">
    <h1 id="t-hero"{entree(1)}>Des images qui font vivre votre site et vos réseaux.</h1>
    <p class="hero-phrase"{entree(2)}>Photo, vidéo et graphisme à Strasbourg et dans le Bas-Rhin. Devis gratuit sous 48&nbsp;h.</p>
  </div>
  <div class="hero-bas">
    <div class="hero-ligne"{entree(3)}>
      <p class="actions"><a class="btn" href="{lien('/devis/')}">Demander un devis</a> <a class="lien-clair" href="{lien('/projets/')}" data-zoom>Voir nos projets</a></p>
      <p class="hero-credit">Vidéo&nbsp;: reportage pour le <a href="{lien('/projets/croec/')}">CROEC</a></p>
    </div>
    <div class="defile"{entree(4)}>
      <p class="defile-titre">Ils nous ont fait confiance</p>
      <div class="defile-piste"><ul>{defile}</ul><ul aria-hidden="true">{defile.replace('<a ', '<a tabindex="-1" ')}</ul></div>
      <button type="button" class="icone btn-pause" aria-label="Mettre en pause la vidéo et le défilement"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" class="i-pause"><path d="M8 5v14M16 5v14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" class="i-lecture"><path d="M7 4.5v15l12-7.5z" fill="currentColor"/></svg></button>
    </div>
  </div>
</section>

<section class="bloc cylindre-bloc" aria-labelledby="t-cyl">
  <div class="titre-ligne">
    <h2 id="t-cyl">Nos derniers projets</h2>
    <a class="lien-simple" href="{lien('/projets/')}" data-zoom>Voir les {len(C.ORDRE)} projets</a>
  </div>
  <div class="cylindre" role="region" aria-roledescription="carrousel" aria-label="Projets. Flèches gauche et droite pour tourner.">
    <ul class="anneau" style="--n:{len(cyl)}">{anneau}</ul>
  </div>
  <p class="cylindre-legende"><a href="{lien(f'/projets/{cyl[0]}/')}">{e(C.PROJETS[cyl[0]]['court'])}</a><span>{e(C.PROJETS[cyl[0]]['resume'])}</span></p>
  <p class="cylindre-aide">Faites glisser pour tourner, touchez une image pour ouvrir le projet. <button type="button" class="lien-simple pause-cylindre">Arrêter la rotation</button></p>
</section>

<section class="bloc bloc-beige" aria-labelledby="t-services">
  <h2 id="t-services">Ce que nous faisons</h2>
  <ul class="services">{''.join(f"""<li>
    <img src="{cover(s, 240, 'c_fill,ar_1:1,g_auto')}" alt="" loading="lazy" width="120" height="120">
    <div><h3>{e(t)}</h3><p>{e(d)}</p><a href="{lien(f'/projets/{s}/')}">Exemple&nbsp;: {e(C.PROJETS[s]['court'])}</a></div>
  </li>""" for t, d, s in services)}</ul>
</section>

<section class="bloc" aria-labelledby="t-etapes">
  <h2 id="t-etapes">Comment se passe un projet</h2>
  <ol class="etapes">{''.join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in etapes)}</ol>
</section>

<section class="bloc bloc-beige equipe-court" aria-labelledby="t-equipe">
  <div class="equipe-grille">
    <div>
      <h2 id="t-equipe">Tim et Chloé répondent eux-mêmes à vos messages</h2>
      <p>Pas de standard ni de commercial&nbsp;: les deux personnes qui font les photos, les vidéos et les visuels sont celles qui vous répondent.</p>
      <p><a class="lien-simple" href="{lien('/equipe/')}">Faire connaissance</a></p>
    </div>
    <ul class="duo">{''.join(f'<li><span class="cadre attente"><img src="{lien(m["photo"])}" alt="Portrait de {m["nom"]}" loading="lazy" width="400" height="500"></span><p><strong>{m["nom"]}</strong><br>{e(m["role"])}</p></li>' for m in C.EQUIPE)}</ul>
  </div>
</section>

{fin_de_page("Un projet pour votre site ou vos réseaux ?")}'''
    return page("Pech'tacom – Photo, vidéo et graphisme à Strasbourg",
                "Photos, vidéos et visuels pour le site et les réseaux sociaux des entreprises, associations et particuliers de Strasbourg et du Bas-Rhin.",
                corps, chemin=BASE + "/", classe="p-accueil", accueil=True)


def fin_de_page(titre):
    return f'''<section class="fin" aria-labelledby="t-fin">
  <img class="fin-logo" src="{lien('/assets/logos/logo-degrade.webp')}" alt="" width="96" height="96" loading="lazy">
  <h2 id="t-fin">{e(titre)}</h2>
  <p>Répondez à 4 questions, on vous envoie un devis gratuit.</p>
  <p><a class="btn" href="{lien('/devis/')}">Demander un devis</a></p>
  <p class="petit">Vous préférez écrire&nbsp;? {copier_email()}</p>
</section>'''


def zoom_chargement():
    """Écran « zoom sur les projets » (environ 1,5 s, seulement après un clic vers cette page) :
    colonne de gauche vers le bas, colonne du milieu vers le haut, colonne de droite vers le bas,
    puis l'écran plonge dans le premier projet."""
    o = C.ORDRE
    cols = [
        [o[3], o[4], o[5], o[6], o[7], o[8]],
        [o[9], o[10], o[0], o[1], o[2], o[3]],   # le premier projet est en 3e position
        [o[6], o[7], o[8], o[9], o[10], o[1]],
    ]
    out = []
    for k, col in enumerate(cols):
        imgs = []
        for copie in range(2):
            for j, s in enumerate(col):
                premier = k == 1 and copie == 1 and j == 2
                # Mêmes adresses que le carrousel de l'accueil : déjà en cache si l'on vient de l'accueil.
                taille = "100vw" if premier else "(max-width: 768px) 160px, 280px"
                imgs.append(f'<img data-src="{cover(s, 520, "c_fill,ar_3:4,g_auto")}" data-srcset="{cover_srcset(s, (320, 520, 800), "c_fill,ar_3:4,g_auto")}" data-sizes="{taille}" alt="" width="480" height="640"{" data-premier" if premier else ""}>')
        out.append(f'<div class="zc-col" data-sens="{"haut" if k == 1 else "bas"}">{"".join(imgs)}</div>')
    return f'''<div class="zoom-chargement" id="zoom-chargement" aria-hidden="true">{"".join(out)}</div>
<script>{ZOOM_JS}</script>'''


ZOOM_JS = """(function(){var z=document.getElementById('zoom-chargement'),h=document.documentElement;
if(!h.classList.contains('zoom-actif')){z.remove();return}
var fini=false,imgs=[].slice.call(z.querySelectorAll('img')),t0=performance.now();
imgs.forEach(function(i){i.sizes=i.dataset.sizes;i.srcset=i.dataset.srcset;i.src=i.dataset.src});
function fin(vite){if(fini)return;fini=true;h.classList.add('zoom-fini');
var f=z.animate([{opacity:1},{opacity:0}],{duration:vite?150:300,fill:'forwards'});f.onfinish=function(){z.remove()}}
z.addEventListener('click',function(){fin(true)});addEventListener('keydown',function(){fin(true)},{once:true});
setTimeout(function(){fin(true)},3200);
function demarrer(){if(fini)return;var vh=innerHeight,vw=innerWidth,cols=z.querySelectorAll('.zc-col'),D=Math.min(vh*1.3,1400),dur=800,ease='cubic-bezier(.65,0,.25,1)';
cols.forEach(function(c){var H=c.scrollHeight,a,b;
if(c.dataset.sens==='haut'){var p=c.querySelector('[data-premier]');b=vh/2-(p.offsetTop+p.offsetHeight/2);a=Math.min(0,b+D)}
else{a=Math.min(0,vh-H);b=Math.min(0,a+D)}
c.animate([{transform:'translateY('+a+'px)'},{transform:'translateY('+b+'px)'}],{duration:dur,easing:ease,fill:'forwards'})});
setTimeout(function(){if(fini)return;var p=z.querySelector('[data-premier]'),r=p.getBoundingClientRect(),s=Math.max(vw/r.width,vh/r.height),
c=p.cloneNode();c.className='zoom-plein';c.style.cssText='left:'+r.left+'px;top:'+r.top+'px;width:'+r.width+'px;height:'+r.height+'px';z.appendChild(c);p.style.visibility='hidden';
c.animate([{transform:'none',borderRadius:'14px'},{transform:'translate('+((vw-r.width*s)/2-r.left)+'px,'+((vh-r.height*s)/2-r.top)+'px) scale('+s+')',borderRadius:'0'}],{duration:420,easing:'cubic-bezier(.7,0,.2,1)',fill:'forwards'});
cols.forEach(function(k){k.animate([{opacity:1},{opacity:0}],{duration:300,fill:'forwards'})});
setTimeout(function(){fin(false)},420)},dur)}
(function attendre(){if(fini)return;if(imgs.every(function(i){return i.complete})||performance.now()-t0>700)requestAnimationFrame(demarrer);else setTimeout(attendre,40)})()})();"""


def projets():
    filtres = '<button type="button" class="filtre" aria-pressed="true" data-filtre="tout">Tous</button>' + "".join(
        f'<button type="button" class="filtre" aria-pressed="false" data-filtre="{c}">{e(l)}</button>' for c, l in C.FILTRES)
    corps = f'''
{zoom_chargement()}
<section class="bloc tete">
  <h1{entree(1)}>Nos projets</h1>
  <p class="chapo"{entree(2)}>Les photos, vidéos et visuels que nous avons livrés à des entreprises, associations et particuliers de Strasbourg et des environs.</p>
  <div class="filtres" role="group" aria-label="Filtrer les projets"{entree(3)}>{filtres}</div>
  <ul class="vignettes" id="liste-projets">{''.join(vignette(s, "h2", min(i + 4, 8)) for i, s in enumerate(C.ORDRE))}</ul>
  <p class="vide" hidden>Aucun projet dans cette catégorie pour l'instant.</p>
  <p class="petit">Liste mise à jour le {MAJ}.</p>
</section>
{fin_de_page("Votre projet pourrait être le suivant")}'''
    return page("Nos projets – Pech'tacom", "Projets photo, vidéo, réseaux sociaux et graphisme réalisés par Pech'tacom.",
                corps, chemin=BASE + "/projets/", classe="p-projets")


def galerie(slug):
    p, m = C.PROJETS[slug], MEDIAS[slug]
    items = m["media"][1:] if m["media"] and m["media"][0]["id"] == m["hero_id"] and len(m["media"]) > 1 else m["media"]
    out, n = [], len(items)
    for i, it in enumerate(items, 1):
        r = it["r"]
        if it["kind"] == "video":
            out.append(f'''<li style="--r:{r}"><button type="button" class="media media-video attente" data-type="video" data-webm="{video_src(it['id'], 'vp9')}" data-mp4="{video_src(it['id'], 'h264')}" aria-label="Lire la vidéo {i} sur {n}">
  <img src="{img_url(it['id'], 'jpg', 600, 'video')}" srcset="{srcset(it['id'], 'jpg', (400, 800), 'video')}" sizes="(max-width: 768px) 60vw, 25vw" alt="" loading="lazy"><span class="lecture" aria-hidden="true"></span></button></li>''')
        else:
            alt = f"{p['court']}, photo {i} sur {n}"
            out.append(f'''<li style="--r:{r}"><button type="button" class="media attente" data-type="image" data-src="{img_url(it['id'], it['ext'], 2000)}" aria-label="Agrandir : {e(alt)}">
  <img src="{img_url(it['id'], it['ext'], 800)}" srcset="{srcset(it['id'], it['ext'])}" sizes="(max-width: 768px) 70vw, 35vw" alt="{e(alt)}" loading="lazy"></button></li>''')
    return "".join(out)


def projet(slug, suivant):
    p, m = C.PROJETS[slug], MEDIAS[slug]
    infos = [("Prestations", ", ".join(p["services"])), ("Client", p["client"]), ("Date", p.get("mois") or p["annee"])]
    if p.get("lieu"):
        infos.insert(2, ("Lieu", p["lieu"]))
    s = C.PROJETS[suivant]
    corps = f'''
<article class="projet">
  <header class="projet-une">
    <img src="{img_url(m['hero_id'], m['hero_ext'], 1600)}" srcset="{srcset(m['hero_id'], m['hero_ext'], (800, 1200, 1600, 2400))}" sizes="100vw" alt="" width="1600" height="1000" fetchpriority="high">
    <div class="projet-une-voile" aria-hidden="true"></div>
    <div class="projet-une-texte">
      <p{entree(1)}><a class="lien-clair" href="{lien('/projets/')}" data-zoom>Tous les projets</a></p>
      <h1{entree(2)}>{e(p['titre']).replace('Marche nocturne', 'Marche&nbsp;nocturne')}</h1>
      <p class="projet-services"{entree(3)}>{e(', '.join(p['services']))}, {p['annee']}</p>
    </div>
  </header>
  <div class="projet-corps">
    <dl class="infos"{entree(4)}>{''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in infos)}</dl>
    <div class="texte"{entree(5)}><p class="chapo">{e(p['resume'])}</p>{''.join(f'<p>{e(t)}</p>' for t in p['texte'])}</div>
  </div>
  <section aria-labelledby="t-galerie" class="projet-galerie">
    <h2 id="t-galerie">Ce que nous avons livré</h2>
    <ul class="galerie">{galerie(slug)}</ul>
  </section>
  <a class="suivant" href="{lien(f'/projets/{suivant}/')}">
    <span class="cadre attente"><img src="{cover(suivant, 1200, 'c_fill,ar_21:9,g_auto')}" srcset="{cover_srcset(suivant, (800, 1200, 1800), 'c_fill,ar_21:9,g_auto')}" sizes="100vw" alt="" loading="lazy" width="1200" height="514"></span>
    <span class="suivant-texte"><span>Projet suivant</span><strong>{e(s['court'])}</strong></span>
  </a>
</article>
{fin_de_page("Un projet comme celui-ci ?")}
<dialog class="visionneuse" id="visionneuse" aria-label="Visionneuse">
  <div class="v-media"></div>
  <button type="button" class="v-btn v-fermer" aria-label="Fermer">{ICONES["croix"]}</button>
  <button type="button" class="v-btn v-prec" aria-label="Précédent">‹</button>
  <button type="button" class="v-btn v-suiv" aria-label="Suivant">›</button>
  <p class="v-compteur" aria-live="polite"></p>
</dialog>'''
    return page(f"{p['titre']} – Pech'tacom", p["resume"], corps, chemin=BASE + "/projets/", classe="p-projet", progression=True, sur_image=True)


def equipe():
    corps = f'''
<section class="bloc tete">
  <h1{entree(1)}>Pech'tacom, c'est Tim et Chloé</h1>
  <p class="chapo"{entree(2)}>Deux personnes, basées à Strasbourg, qui font elles-mêmes tout le travail&nbsp;: du premier échange à la livraison des fichiers.</p>
  <ul class="portraits">{''.join(f'<li{entree(3 + i)}><span class="cadre attente"><img src="{lien(m["photo"])}" alt="Portrait de {m["nom"]}" width="400" height="500"></span><h2>{m["nom"]}</h2><p class="role">{e(m["role"])}</p><p>{e(m["bio"])}</p></li>' for i, m in enumerate(C.EQUIPE))}</ul>
</section>
<section class="bloc bloc-beige" aria-labelledby="t-faq" id="questions">
  <h2 id="t-faq">Vos questions</h2>
  <div class="faq">{''.join(f'<details><summary>{e(q)}</summary><p>{e(r)}</p></details>' for q, r in C.FAQ)}</div>
</section>
{fin_de_page("On travaille ensemble ?")}'''
    return page("L'équipe – Pech'tacom", "Tim, photographe et vidéaste, et Chloé, directrice artistique : l'équipe de Pech'tacom à Strasbourg.",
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
  <h1{entree(1)}>Demander un devis</h1>
  <p class="chapo"{entree(2)}>4 questions en un clic, puis vos coordonnées. Devis gratuit et sans engagement.</p>
  <div class="progression" aria-hidden="true"><span style="width:{100/total:.0f}%"></span></div>
  <form id="form-devis" novalidate{entree(3)}>
    <input type="hidden" name="access_key" value="c65cbc5b-dbaa-4faa-9e58-1771724d14b2">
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
    <h2><span class="coche-merci" aria-hidden="true"><svg viewBox="0 0 24 24" width="28" height="28"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></span>Demande envoyée</h2>
    <p>Merci. Tim ou Chloé vous répond sous 48&nbsp;h, au téléphone ou par e-mail selon ce que vous avez indiqué.</p>
    <dl class="recap" id="recap"></dl>
    <p><button type="button" class="lien-simple" data-imprimer>Imprimer ma demande</button></p>
    <p>En attendant, vous pouvez <a href="{lien('/projets/')}" data-zoom>regarder nos projets</a>.</p>
  </div>
  <p class="petit alternative">Vous préférez écrire directement&nbsp;? {copier_email()}</p>
</section>'''
    return page("Demander un devis – Pech'tacom", "Demandez un devis gratuit pour vos photos, vidéos ou visuels en répondant à 4 questions.",
                corps, chemin=BASE + "/devis/", classe="p-devis", cta=False)


def index_recherche():
    r = []
    for s in C.ORDRE:
        p = C.PROJETS[s]
        r.append({"t": p["court"], "d": p["resume"], "u": lien(f"/projets/{s}/"), "k": "Projet",
                  "m": " ".join([p["titre"], p["client"], p.get("lieu") or "", " ".join(p["services"]), " ".join(p["texte"])])})
    r += [
        {"t": "L'équipe", "d": "Tim, photographe et vidéaste, et Chloé, directrice artistique.", "u": lien("/equipe/"), "k": "Page", "m": "tim chloé équipe à propos qui sommes-nous"},
        {"t": "Demander un devis", "d": "4 questions, devis gratuit sous 48 h.", "u": lien("/devis/"), "k": "Page", "m": "devis prix tarif contact contacter"},
        {"t": "Tous les projets", "d": "Photos, vidéos, réseaux sociaux et graphisme.", "u": lien("/projets/"), "k": "Page", "m": "projets réalisations portfolio"},
    ]
    for q, rep in C.FAQ:
        r.append({"t": q, "d": rep, "u": lien("/equipe/#questions"), "k": "Question", "m": ""})
    return json.dumps(r, ensure_ascii=False)


def ecrire(chemin, contenu):
    f = SORTIE / chemin
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(contenu)


def main():
    for d in ("projets", "equipe", "devis", "assets"):
        shutil.rmtree(SORTIE / d, ignore_errors=True)
    ecrire("index.html", accueil())
    ecrire("projets/index.html", projets())
    for i, s in enumerate(C.ORDRE):
        ecrire(f"projets/{s}/index.html", projet(s, C.ORDRE[(i + 1) % len(C.ORDRE)]))
    ecrire("equipe/index.html", equipe())
    ecrire("devis/index.html", devis())
    ecrire("assets/recherche.json", index_recherche())
    for f in ("site.css", "site.js"):
        shutil.copy(ICI / f, SORTIE / "assets" / f)
    shutil.copytree(ICI / "fonts", SORTIE / "assets" / "fonts", dirs_exist_ok=True)
    shutil.copytree(ICI / "logos", SORTIE / "assets" / "logos", dirs_exist_ok=True)
    shutil.copytree(ICI / "equipe", SORTIE / "assets" / "equipe", dirs_exist_ok=True)
    print("Pages générées dans", SORTIE)


if __name__ == "__main__":
    main()
