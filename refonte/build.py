#!/usr/bin/env python3
"""Génère le site Pech'tacom.

Usage :
  python3 refonte/build.py            -> aperçu dans /v2 (non indexé)
  python3 refonte/build.py --racine   -> le site public, à la racine du dépôt

Les textes sont dans contenu.py, les photos et vidéos dans medias.json.
"""
import base64, datetime, hashlib, html, json, re, shutil, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path.insert(0, str(ICI))
import contenu as C

EN_LIGNE = "--racine" in sys.argv
BASE = "" if EN_LIGNE else "/v2"
SORTIE = RACINE if EN_LIGNE else RACINE / "v2"
CLOUD = "https://res.cloudinary.com/deteat3at"
MEDIAS = json.load(open(ICI / "medias.json"))
# Deux couleurs par photo (haut, bas), relevées par couleurs.py : affichées pendant le chargement de l'écran zoom.
COULEURS = json.load(open(ICI / "couleurs.json")) if (ICI / "couleurs.json").exists() else {}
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
           # Prestations : ici et non dans site.js, pour que l'animation marche même si on clique avant la fin du chargement.
           "var clic=null;addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-presta] h3 a');"
           "if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;clic=a.closest('[data-presta]').querySelector('img');"
           "try{sessionStorage.setItem('pt-presta',a.pathname)}catch(x){}});"
           "addEventListener('pageswap',function(e){var t=e.activation,x=clic;clic=null;if(!e.viewTransition)return;"
           "if(!x&&t&&t.navigationType==='traverse'&&t.entry&&t.entry.url&&new URL(t.entry.url).pathname===h.dataset.accueil)x=document.getElementById('presta-image');"
           "if(!x)return;x.style.viewTransitionName='presta';x.style.borderRadius='0';"
           "e.viewTransition.finished.then(function(){x.style.viewTransitionName='';x.style.borderRadius=''})});"
           "addEventListener('pagereveal',function(e){var c=null;try{c=sessionStorage.getItem('pt-presta');sessionStorage.removeItem('pt-presta')}catch(x){}"
           "if(!e.viewTransition)return;h.classList.add('vt');"
           # Prestations : l'icône cliquée devient la grande image de la page, et inversement au retour.
           "var de=window.navigation&&navigation.activation&&navigation.activation.from,p=/\\/prestations\\/([^\\/]+)\\//,"
           "m=de&&de.url&&p.exec(de.url),x=null;"
           "if(c===location.pathname)x=document.getElementById('presta-image');"
           "else if(m&&navigation.activation.navigationType==='traverse')x=document.querySelector('[data-presta='+m[1]+'] img');"
           "if(x){h.classList.add('vt-presta');x.style.viewTransitionName='presta';"
           "e.viewTransition.finished.then(function(){x.style.viewTransitionName='';h.classList.remove('vt-presta')})}"
           "var a=window.navigation&&navigation.activation;if(a&&a.navigationType==='traverse'){h.classList.add('retour');"
           "e.viewTransition.finished.then(function(){h.classList.remove('retour')})}})"
           "})(document.documentElement)")


def copier_email(classe=""):
    return (f'<span class="email {classe}"><a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a>'
            f'<button type="button" class="copier" data-copier="{C.CONTACT_EMAIL}">{ICONES["copier"]}<span>Copier</span></button></span>')


# ---------- SEO : données structurées, adresses, image de partage ----------
SITE = "https://pechtacom.fr"
ENTREPRISE = {"@type": "ProfessionalService", "@id": SITE + "/#entreprise", "name": "Pech'tacom", "url": SITE + "/"}


def entreprise():
    """Fiche complète de l'entreprise : uniquement des informations visibles sur le site."""
    return ENTREPRISE | {
        "alternateName": "Pechtacom",
        "description": "Photo, vidéo, site web et graphisme à Strasbourg et dans le Bas-Rhin, pour les entreprises, les associations et les particuliers.",
        "email": C.CONTACT_EMAIL,
        "logo": SITE + "/assets/apple-touch-icon.png",
        "image": SITE + "/assets/partage.jpg",
        "address": {"@type": "PostalAddress", "addressLocality": "Strasbourg", "addressRegion": "Grand Est", "addressCountry": "FR"},
        "areaServed": [{"@type": "City", "name": "Strasbourg"}, {"@type": "AdministrativeArea", "name": "Bas-Rhin"}],
        "priceRange": "À partir de 485 €",
        "knowsAbout": ["Photographie", "Vidéo", "Prise de vues par drone", "Création de site web", "Graphisme"],
        "founder": [{"@type": "Person", "name": m["nom"], "jobTitle": m["role"]} for m in C.EQUIPE],
        "sameAs": [u for _, u in C.RESEAUX],
    }


def fil(*etapes):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate([("Accueil", "/"), *etapes], 1)]}


def json_ld(blocs):
    if not blocs:
        return ""
    d = json.dumps({"@context": "https://schema.org", "@graph": blocs}, ensure_ascii=False).replace("</", "<\\/")
    return f'\n  <script type="application/ld+json">{d}</script>'


def csp(page_html):
    """Le navigateur n'exécute que nos scripts : site.js et les scripts de la page, reconnus par leur empreinte."""
    scripts = [s for attrs, s in re.findall(r"<script([^>]*)>(.*?)</script>", page_html, re.S) if "src=" not in attrs and "json" not in attrs]
    h = " ".join(sorted({"'sha256-" + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() + "'" for s in scripts}))
    regle = (f"default-src 'self'; script-src 'self' {h}; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://res.cloudinary.com; "
             "media-src 'self' https://res.cloudinary.com; connect-src 'self' https://api.web3forms.com; "
             "form-action https://api.web3forms.com; base-uri 'none'; object-src 'none'; frame-src 'none'")
    return page_html.replace("<!--CSP-->", f'<meta http-equiv="Content-Security-Policy" content="{regle}">')


def version(f):
    return hashlib.sha256((ICI / f).read_bytes()).hexdigest()[:8]


def page(titre, description, corps, *, chemin, adresse=None, donnees=(), partage=None, indexer=True, classe="", cta=True, accueil=False, progression=False, sur_image=False):
    adresse = SITE + (adresse or chemin[len(BASE):])
    partage = partage or SITE + "/assets/partage.jpg"
    robots = '' if EN_LIGNE and indexer else '\n  <meta name="robots" content="noindex, nofollow">'
    loader = LOADER if accueil else ""
    barre = "" if not cta else f'''
<div class="cta-mobile"><a class="btn" href="{lien('/devis/')}">Demander un devis</a></div>'''
    actif = lambda p: ' aria-current="page"' if chemin.startswith(BASE + p) else ''
    prog = '<div class="progression-lecture" aria-hidden="true"><span></span></div>' if progression else ''
    sur_image = " entete-sur-image" if (accueil or sur_image) else ""
    canonique = f'''
  <link rel="canonical" href="{adresse}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Pech'tacom">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:title" content="{e(titre)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{adresse}">
  <meta property="og:image" content="{partage}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">''' if indexer else ""
    return csp(f'''<!DOCTYPE html>
<html lang="fr" data-accueil="{BASE}/">
<head>
  <meta charset="UTF-8">
  <!--CSP-->
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="only light">{robots}
  <title>{e(titre)}</title>
  <meta name="description" content="{e(description)}">{canonique}{json_ld(donnees)}
  <link rel="icon" href="/assets/favicon.ico">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="preload" href="{lien('/assets/fonts/nunito.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{lien('/assets/fonts/mazzard-semibold.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{lien('/assets/site.css')}?v={version('site.css')}">
  <script>{TETE_JS}</script>
  <link rel="preconnect" href="{CLOUD}">{'<link rel="expect" href="#presta-image" blocking="render">' if classe == "p-presta" else ""}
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
<script src="{lien('/assets/site.js')}?v={version('site.js')}" defer fetchpriority="high"></script>
</body>
</html>
''')


def pied():
    return f'''<footer class="pied">
  <div class="pied-in">
    <div>
      <img src="{lien('/assets/logos/logo-blanc.webp')}" alt="Pech'tacom" width="140" height="78" loading="lazy">
      <p>Photo, vidéo, site web et graphisme à Strasbourg et dans le Bas-Rhin.</p>
    </div>
    <div>
      <p class="pied-titre">Nous écrire</p>
      <p>{copier_email("email-clair")}</p>
      <ul class="reseaux">{''.join(f'<li><a href="{u}" rel="noopener" target="_blank">{n}</a></li>' for n, u in C.RESEAUX)}</ul>
    </div>
    <div>
      <p class="pied-titre">Prestations</p>
      <ul class="liens-pied">{''.join(f'<li><a href="{lien(f"/prestations/{s}/")}">{e(p["nom"])}</a></li>' for s, p in C.PRESTATIONS.items())}</ul>
    </div>
    <div>
      <p class="pied-titre">Le site</p>
      <ul class="liens-pied">
        <li><a href="{lien('/projets/')}" data-zoom>Projets</a></li>
        <li><a href="{lien('/equipe/')}">L'équipe</a></li>
        <li><a href="{lien('/devis/')}">Demander un devis</a></li>
        <li><a href="{lien('/mentions-legales/')}">Mentions légales et confidentialité</a></li>
      </ul>
    </div>
  </div>
  <p class="pied-bas">© 2026 Pech'tacom. Ce site n'utilise pas de cookies de suivi.</p>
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


def courbe(points, tension=1 / 6):
    """Courbe lisse qui passe par tous les points (Catmull-Rom convertie en courbes de Bézier)."""
    d = f"M{points[0][0]} {points[0][1]}"
    for i in range(len(points) - 1):
        p0, p1, p2 = points[max(i - 1, 0)], points[i], points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension, p1[1] + (p2[1] - p0[1]) * tension)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension, p2[1] - (p3[1] - p1[1]) * tension)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]}"
    return d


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


FLECHE = '<svg class="fleche" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def image_prestation(slug, w, format_):
    """Photo d'un projet (Cloudinary) ou image du dossier prestations. La même sert à l'icône et à la grande image."""
    im = C.PRESTATIONS[slug]["image"]
    if im.endswith(".webp"):
        return lien(f"/assets/prestations/{'icone-' if w <= 240 else ''}{im}")
    if im.startswith("photo:"):
        return f"{CLOUD}/image/upload/c_fill,ar_{format_},g_auto,f_auto,q_auto,w_{w}/{im[6:]}"
    if im.startswith("video:"):
        return f"{CLOUD}/video/upload/so_3,c_fill,ar_{format_},g_center,f_auto,q_auto,w_{w}/{im[6:]}.jpg"
    return cover(im, w, f"c_fill,ar_{format_},g_auto")


def cartes_prestations(sauf=None):
    """Cartes cliquables : le lien du titre couvre toute la carte, sauf le lien vers l'exemple."""
    out = ""
    for s, p in C.PRESTATIONS.items():
        if s == sauf:
            continue
        ex = f"""<a class="exemple" href="{lien(f"/projets/{p['exemples'][0]}/")}">Exemple&nbsp;: {e(C.PROJETS[p['exemples'][0]]['court'])}</a>""" if p["exemples"] else '<span class="exemple">Exemple&nbsp;: ce site</span>'
        out += f"""<li data-presta="{s}">
    <img src="{image_prestation(s, 240, '1:1')}" alt="" loading="lazy" width="120" height="120">
    <div><h3><a href="{lien(f'/prestations/{s}/')}">{e(p['nom'])}{FLECHE}</a></h3><p>{e(p['carte'])}</p>{ex if not sauf else ''}</div>
  </li>"""
    return f'<ul class="services">{out}</ul>'


def prestation(slug):
    p = C.PRESTATIONS[slug]
    adresse, devis_ = f"/prestations/{slug}/", lien("/devis/") + f"?besoin={p['besoin']}"
    icone, locale = image_prestation(slug, 240, "1:1"), p["image"].endswith(".webp")
    src = image_prestation(slug, 1200, "4:3")
    jeu = "" if locale else f' srcset="{", ".join(f"{image_prestation(slug, w, "4:3")} {w}w" for w in (600, 900, 1200, 1600))}" sizes="(max-width: 1024px) 100vw, 50vw"'
    # Image tirée d'une vidéo : la vidéo reprend au même instant, sans le son, par-dessus l'image.
    film = ""
    if p["image"].startswith("video:"):
        v, x = p["image"][6:], "so_3,du_10,ac_none,c_fill,ar_4:3,g_center"
        film = f'''<video muted playsinline loop preload="none" aria-hidden="true" tabindex="-1" data-webm="{video_src(v, "vp9", 960, x)}" data-mp4="{video_src(v, "h264", 960, x)}" data-webm-mobile="{video_src(v, "vp9", 640, x)}" data-mp4-mobile="{video_src(v, "h264", 640, x)}"></video><button type="button" class="presta-pause" aria-label="Mettre la vidéo en pause" hidden></button>'''
    exemples = f'''
<section class="bloc" aria-labelledby="t-exemples">
  <h2 id="t-exemples">Ce que nous avons déjà fait</h2>
  <ul class="vignettes">{''.join(vignette(s) for s in p['exemples'])}</ul>
</section>''' if p["exemples"] else ""
    corps = f'''
<section class="bloc presta" aria-labelledby="t-presta">
  <div class="presta-texte">
    <h1 id="t-presta"{entree(1)}>{e(p['titre'])}</h1>
    <p class="presta-accroche"{entree(2)}>{e(p['accroche']).replace(' ?', '&nbsp;?')}</p>
    <p{entree(3)}>{e(p['texte']).replace(' :', '&nbsp;:')}</p>
    <p class="actions"{entree(4)}><a class="btn" href="{devis_}">Demander un devis</a> <a class="lien-simple" href="{lien('/#t-services')}">Toutes les prestations</a></p>
  </div>
  <div class="presta-image" id="presta-image" style="background-image:url('{icone}')"><img src="{src}"{jeu} alt="" width="1200" height="900" fetchpriority="high">{film}</div>
</section>
<section class="bloc bloc-beige" aria-labelledby="t-problemes">
  <h2 id="t-problemes">Vous êtes dans ce cas&nbsp;?</h2>
  <ul class="problemes">{''.join(f"<li><h3>{e(q).replace(' ?', '&nbsp;?')}</h3><p>{e(r)}</p></li>" for q, r in p['problemes'])}</ul>
</section>{exemples}
<section class="bloc autres" aria-labelledby="t-autres">
  <h2 id="t-autres">Nos autres prestations</h2>
  {cartes_prestations(sauf=slug)}
</section>
{fin_de_page("Parlons de votre projet", devis_)}'''
    service = {"@type": "Service", "name": p["seo"], "serviceType": p["nom"], "url": SITE + adresse, "description": p["texte"],
               "provider": {"@id": SITE + "/#entreprise"}, "areaServed": [{"@type": "City", "name": "Strasbourg"}, {"@type": "AdministrativeArea", "name": "Bas-Rhin"}]}
    partage = None if locale else image_prestation(slug, 1200, "40:21").replace("f_auto", "f_jpg")
    return page(f"{p['seo']} – Pech'tacom", p["description"], corps, chemin=BASE + adresse, partage=partage, classe="p-presta",
                donnees=[ENTREPRISE, fil((p["nom"], adresse)), service])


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
      <img src="{cover(s, 520, 'c_fill,ar_3:4,g_auto')}" srcset="{cover_srcset(s, (320, 520, 800), 'c_fill,ar_3:4,g_auto')}" sizes="(max-width: 768px) 160px, 280px" alt="{e(C.PROJETS[s]['court'])}" fetchpriority="low" decoding="async" width="520" height="693" draggable="false"></a></li>'''
                     for i, s in enumerate(cyl))
    # Étapes posées sur la courbe (repère 1200 × 600) : x, y du point, texte au-dessus ou en dessous, couleur.
    etapes = [
        ("On en parle", "Vous répondez à 4 questions en ligne. Tim ou Chloé vous rappelle ou vous écrit sous 48 h.", 80, 300, "dessous", "#ffda00"),
        ("Vous recevez le devis", "Gratuit et sans engagement, avec le planning. L'acompte de 30 % vient seulement après votre accord.", 420, 410, "dessus", "#ff5408"),
        ("On crée", "Prise de vues, tournage, montage ou création graphique, chez vous ou en extérieur.", 800, 300, "dessous", "#ff003d"),
        ("Vous publiez", "Des fichiers prêts pour votre site et vos réseaux. Ils vous appartiennent.", 930, 205, "dessus", "#ff003d;--f:var(--degrade)"),
    ]
    points = [(0, 330), (80, 300), (180, 290), (420, 410), (540, 425), (800, 300), (930, 205), (1010, 190), (1200, 265)]
    trace = courbe(points)
    corps = f'''
<section class="hero-moderne dessous-page" aria-labelledby="t-hero">
  <picture class="hero-fond"><source media="(max-width: 768px)" srcset="{poster_m}"><img src="{poster_d}" alt="" width="1600" height="900" fetchpriority="high"></picture>
  <video class="hero-video" muted playsinline loop preload="none" aria-hidden="true" tabindex="-1"
    data-webm="{vid['dw']}" data-mp4="{vid['dm']}" data-webm-mobile="{vid['mw']}" data-mp4-mobile="{vid['mm']}"></video>
  <div class="hero-voile" aria-hidden="true"></div>
  <div class="hero-haut">
    <h1 id="t-hero"{entree(1)}>Des images qui font vivre votre site et vos réseaux.</h1>
    <p class="hero-phrase"{entree(2)}>Photo, vidéo, site web et graphisme à Strasbourg et dans le Bas-Rhin. Devis gratuit sous 48&nbsp;h.</p>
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

<div class="par-dessus">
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
  {cartes_prestations()}
</section>

<section class="parcours" aria-labelledby="t-etapes">
  <div class="parcours-collant">
    <div class="parcours-in">
      <h2 id="t-etapes">Comment se passe un projet</h2>
      <div class="parcours-graphe">
        <svg class="courbe" viewBox="0 0 1200 600" preserveAspectRatio="none" aria-hidden="true">
          <defs>
            <linearGradient id="g-trait" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1200" y2="0"><stop offset="0" stop-color="#ffda00"/><stop offset=".5" stop-color="#ff5408"/><stop offset="1" stop-color="#ff003d"/></linearGradient>
            <linearGradient id="g-aire" gradientUnits="userSpaceOnUse" x1="0" y1="190" x2="0" y2="600"><stop offset="0" stop-color="#ff5408" stop-opacity=".16"/><stop offset="1" stop-color="#ff5408" stop-opacity="0"/></linearGradient>
            <clipPath id="c-trait"><rect class="masque-h" x="-20" y="-20" width="1240" height="640"/></clipPath>
          </defs>
          <path class="trait-fond" d="{trace}"/>
          <g clip-path="url(#c-trait)"><path class="aire" d="{trace} L1200 600 L0 600 Z"/><path class="trait" d="{trace}"/></g>
        </svg>
        <svg class="courbe-v" aria-hidden="true">
          <defs>
            <linearGradient id="g-trait-v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffda00"/><stop offset=".5" stop-color="#ff5408"/><stop offset="1" stop-color="#ff003d"/></linearGradient>
            <clipPath id="c-trait-v"><rect class="masque-v" x="-20" y="0" width="100" height="100000"/></clipPath>
          </defs>
          <path class="trait-fond" d=""/><path class="trait" d="" clip-path="url(#c-trait-v)"/>
        </svg>
        <ol class="parcours-etapes">{''.join(f'<li class="{pos}" style="--x:{x};--y:{y};--c:{c}"><span class="point" aria-hidden="true"></span><h3><span class="num" aria-hidden="true">{i}</span>{e(t)}</h3><p>{e(d).replace(' h.', '&nbsp;h.').replace(' %', '&nbsp;%')}</p></li>' for i, (t, d, x, y, pos, c) in enumerate(etapes, 1))}</ol>
      </div>
    </div>
  </div>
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

{fin_de_page("Un projet pour votre site ou vos réseaux ?")}
</div>'''
    return page("Photo, vidéo, site web et graphisme à Strasbourg – Pech'tacom",
                "Photos, vidéos, sites vitrines et visuels pour les entreprises, les associations et les particuliers de Strasbourg et du Bas-Rhin. Devis gratuit sous 48 h.",
                corps, chemin=BASE + "/", donnees=[entreprise(), {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Pech'tacom", "inLanguage": "fr", "publisher": {"@id": SITE + "/#entreprise"}}], classe="p-accueil", accueil=True)


def fin_de_page(titre, devis_=None):
    return f'''<section class="fin" aria-labelledby="t-fin">
  <img class="fin-logo" src="{lien('/assets/logos/logo-degrade.webp')}" alt="" width="96" height="96" loading="lazy">
  <h2 id="t-fin">{e(titre)}</h2>
  <p>Répondez à 4 questions, on vous envoie un devis gratuit.</p>
  <p><a class="btn" href="{devis_ or lien('/devis/')}">Demander un devis</a></p>
  <p class="petit">Vous préférez écrire&nbsp;? {copier_email()}</p>
</section>'''


def zoom_chargement():
    """Écran « zoom sur les projets » (environ 3,3 s, seulement après un clic vers cette page) :
    des bandes de photos de tous les projets défilent en sens alternés, doucement puis de plus en plus vite,
    puis on plonge dans le mur de photos jusqu'à une photo tirée au hasard."""
    par_projet = []
    for s in C.ORDRE:
        if s == "prestation-immobiliere":
            continue
        imgs = [m for m in MEDIAS[s]["media"] if m["kind"] == "image"]
        par_projet.append([[m["id"], m["ext"], round(m["r"], 3)] + COULEURS.get(m["id"], []) for m in imgs])
    # Une photo de chaque projet à tour de rôle (l'ordre est de toute façon mélangé à l'affichage).
    liste = []
    for k in range(max(len(x) for x in par_projet)):
        liste += [x[k] for x in par_projet if k < len(x)]
    donnees = json.dumps(liste, separators=(",", ":"))
    return f'''<div class="zoom-chargement" id="zoom-chargement" aria-hidden="true"><script type="application/json">{donnees}</script></div>
<script>{ZOOM_JS}</script>'''


ZOOM_JS = """(function(){var z=document.getElementById('zoom-chargement'),h=document.documentElement,fini=false;
function fin(vite){if(fini)return;fini=true;h.classList.add('zoom-fini');if(!z.animate){z.remove();return}
var f=z.animate([{opacity:1},{opacity:0}],{duration:vite?150:380,fill:'forwards'});f.onfinish=function(){z.remove()}}
if(!h.classList.contains('zoom-actif')){z.remove();return}
setTimeout(function(){fin(true)},5500);
z.addEventListener('click',function(){fin(true)});addEventListener('keydown',function(){fin(true)},{once:true});
try{
var L=JSON.parse(z.querySelector('script').textContent),U='https://res.cloudinary.com/deteat3at/image/upload/f_auto,q_auto,w_';
function u(m,w){return U+w+'/'+m[0]+'.'+m[1]}
var vw=innerWidth,vh=innerHeight,nc=vw>=1800?8:vw>=1200?6:vw>=769?5:4,gap=vw>768?12:8,cw=(vw-gap*(nc+1))/nc,
tel=vw<=768,D=Math.max(vh*(tel?1.4:1.8),1100),T1=1900,T2=1000,dpr=Math.min(window.devicePixelRatio||1,3);
for(var i=L.length-1;i>0;i--){var j=Math.random()*(i+1)|0,t=L[i];L[i]=L[j];L[j]=t}
var mur=document.createElement('div');mur.className='zc-mur';z.appendChild(mur);
var cols=[],k=0;
for(i=0;i<nc;i++){var c=document.createElement('div');c.className='zc-col';mur.appendChild(c);var col={el:c,haut:i%2===1,t:[]},est=0;
while(est<vh*1.3+D){var m=L[k++%L.length],d=document.createElement('div');d.className='zc-t';d.style.aspectRatio=String(m[2]);
if(m[3])d.style.background='linear-gradient('+m[3]+','+m[4]+')';d.m=m;c.appendChild(d);col.t.push(d);est+=cw/m[2]+gap}
cols.push(col)}
var hasard=function(a,b){return a+Math.random()*(b-a)};
cols.forEach(function(col){var H=col.el.scrollHeight,Dk=D*hasard(.85,1.15),b;col.H=H;col.D=Dk;
b=col.haut?hasard(vh-H,-Dk):hasard(vh-H+Dk,0);col.b=Math.min(0,Math.max(vh-H,b));col.a=col.haut?col.b+Dk:col.b-Dk});
// Photo d'arrivée : dans une colonne du milieu, là où elle finira au centre ; sur téléphone, plutôt en hauteur
// pour que la plongée ne grossisse pas trop.
var cc=cols[1+(Math.random()*(nc-2)|0)],H=cc.H,smin=vw/cw,place=cc.t.filter(function(d){var y=d.offsetTop+d.offsetHeight/2;
return cc.haut?(y>=vh/2+cc.D&&y<=H-vh/2):(y>=vh/2&&y<=H-vh/2-cc.D)}),bien=place.filter(function(d){return vh/d.offsetHeight<=smin*1.8});
var choix=bien.length?bien:place.length?place:[cc.t[cc.t.length>>1]],fd=choix[Math.random()*choix.length|0],fh=fd.offsetHeight,s=Math.max(smin,vh/fh);
fd.className+=' zc-finale';cc.b=vh/2-(fd.offsetTop+fh/2);cc.a=cc.haut?cc.b+cc.D:cc.b-cc.D;
// On ne charge que les photos qui passeront à l'écran, dans l'ordre où elles arrivent.
var aCharger=[],debut=[];
cols.forEach(function(col){col.el.style.transform='translateY('+col.a+'px)';var lo=-Math.max(col.a,col.b),hi=-Math.min(col.a,col.b)+vh;
col.t.forEach(function(d){var y=d.offsetTop,hh=d.offsetHeight;if(y+hh<lo||y>hi)return;
var y0=y+col.a,ordre=y0+hh<=0?-(y0+hh):y0>=vh?y0-vh:-1;aCharger.push({d:d,o:ordre})})});
aCharger.sort(function(a,b){return a.o-b.o});
aCharger.forEach(function(x,n){var im=document.createElement('img'),m=x.d.m;im.alt='';im.decoding='async';im.fetchPriority=x.o<0?'high':'low';
im.onload=function(){im.className='ok'};if(tel)im.src=u(m,240);else{im.sizes=Math.ceil(cw)+'px';im.srcset=u(m,240)+' 240w, '+u(m,360)+' 360w, '+u(m,480)+' 480w';im.src=u(m,480)}
x.d.appendChild(im);if(x.o<0)debut.push(im)});
// Version nette de la photo d'arrivée, préparée en arrière-plan puis glissée à sa place une fois décodée.
var besoin=Math.ceil(cw*s*dpr),W=[800,1200,1600,2000].filter(function(w){return w>=besoin})[0]||2000,net=new Image(),fimg=fd.querySelector('img');
net.src=u(fd.m,W);if(net.decode)net.decode().then(function(){if(fini||!fimg)return;fimg.removeAttribute('srcset');fimg.src=net.src;fimg.className='ok'}).catch(function(){});
// Défilement : doux au départ, de plus en plus rapide ; la plongée prend le relais à la même vitesse.
var r=(2.67/3)*(T2/T1),anims=[];
cols.forEach(function(col){var mi=col.a+(col.b-col.a)/(1+r);
anims.push(col.el.animate([{transform:'translateY('+col.a+'px)',easing:'cubic-bezier(.6,0,.85,.6)'},{transform:'translateY('+mi+'px)',offset:T1/(T1+T2),easing:'cubic-bezier(.2,.6,.4,1)'},{transform:'translateY('+col.b+'px)'}],{duration:T1+T2,fill:'forwards'}))});
// Plongée : tout le mur grossit vers la photo d'arrivée, jusqu'à ce qu'elle remplisse l'écran.
var px=cc.el.offsetLeft+cw/2,kf=[];mur.style.transformOrigin=((s*px-vw/2)/(s-1))+'px '+(vh/2)+'px';
for(i=0;i<=10;i++)kf.push({transform:'scale('+Math.pow(s,Math.pow(i/10,1.7))+')'});
var plonge=mur.animate(kf,{duration:T2,delay:T1,fill:'both'});
anims.push(plonge,fd.animate([{borderRadius:'12px'},{borderRadius:'0px'}],{duration:T2,delay:T1,fill:'both'}));
// Pilote : tant que les premières photos ne sont pas arrivées, le départ reste très lent ;
// si elles n'arrivent toujours pas (connexion trop lente), on passe directement à la page.
var t0=performance.now(),vitesse=1,sombre=false;
(function pilote(){if(fini)return;var ct=anims[0].currentTime||0;
if(ct<700&&debut.length){var ok=debut.filter(function(i){return i.complete&&i.naturalWidth}).length/debut.length,v=ok>=.75?1:ok>=.4?.45:.15;
if(performance.now()-t0>2200&&ok<.5){fin(true);return}
if(v!==vitesse){vitesse=v;anims.forEach(function(a){a.playbackRate=v})}}
else if(vitesse!==1){vitesse=1;anims.forEach(function(a){a.playbackRate=1})}
if(!sombre&&ct>=T1+150){sombre=true;z.classList.add('zc-sombre')}
requestAnimationFrame(pilote)})();
plonge.onfinish=function(){if(fini)return;var w=cw*s,hh=fh*s,src=net.complete&&net.naturalWidth?net.src:(fimg&&fimg.complete&&fimg.naturalWidth?fimg.currentSrc||fimg.src:'');
if(src){var p=document.createElement('img');p.className='zoom-plein';p.alt='';p.src=src;p.style.cssText='left:'+(vw-w)/2+'px;top:'+(vh-hh)/2+'px;width:'+w+'px;height:'+hh+'px';z.appendChild(p)}
fin(false)}
}catch(e){fin(true)}})();"""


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
</section>
{fin_de_page("Votre projet pourrait être le suivant")}'''
    return page("Nos projets photo, vidéo et graphisme – Pech'tacom",
                f"{len(C.ORDRE)} projets photo, vidéo, drone, réseaux sociaux et graphisme réalisés à Strasbourg et dans le Bas-Rhin pour des entreprises et des associations.",
                corps, chemin=BASE + "/projets/", donnees=[ENTREPRISE, fil(("Projets", "/projets/")), {"@type": "CollectionPage", "name": "Nos projets", "url": SITE + "/projets/", "mainEntity": {
                    "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "name": C.PROJETS[s]["titre"], "url": f"{SITE}/projets/{s}/"} for i, s in enumerate(C.ORDRE, 1)]}}], classe="p-projets")


def galerie(slug):
    p, m = C.PROJETS[slug], MEDIAS[slug]
    items = m["media"][1:] if m["media"] and m["media"][0]["id"] == m["hero_id"] and len(m["media"]) > 1 else m["media"]
    out, n = [], len(items)
    for i, it in enumerate(items, 1):
        r = it["r"]
        if it["kind"] == "video":
            out.append(f'''<li style="--r:{r}"><button type="button" class="media media-video attente" data-type="video" data-webm="{video_src(it['id'], 'vp9')}" data-mp4="{video_src(it['id'], 'h264')}" aria-label="Lire la vidéo {i} sur {n}">
  <img src="{img_url(it['id'], 'jpg', 600, 'video')}" srcset="{srcset(it['id'], 'jpg', (400, 800), 'video')}" sizes="(max-width: 768px) 60vw, 25vw" alt="" loading="lazy" width="800" height="{round(800 / r)}"><span class="lecture" aria-hidden="true"></span></button></li>''')
        else:
            alt = f"{p['court']}, photo {i} sur {n}"
            out.append(f'''<li style="--r:{r}"><button type="button" class="media attente" data-type="image" data-src="{img_url(it['id'], it['ext'], 2000)}" aria-label="Agrandir : {e(alt)}">
  <img src="{img_url(it['id'], it['ext'], 800)}" srcset="{srcset(it['id'], it['ext'])}" sizes="(max-width: 768px) 70vw, 35vw" alt="{e(alt)}" loading="lazy" width="800" height="{round(800 / r)}"></button></li>''')
    return "".join(out)


def projet(slug, suivant):
    p, m = C.PROJETS[slug], MEDIAS[slug]
    infos = [("Prestations", ", ".join(p["services"])), ("Client", p["client"]), ("Date", p.get("mois") or p["annee"])]
    if p.get("lieu"):
        infos.insert(2, ("Lieu", p["lieu"]))
    s = C.PROJETS[suivant]
    corps = f'''
<article class="projet">
  <header class="projet-une dessous-page">
    <img src="{img_url(m['hero_id'], m['hero_ext'], 1600)}" srcset="{srcset(m['hero_id'], m['hero_ext'], (800, 1200, 1600, 2400))}" sizes="100vw" alt="" width="1600" height="1000" fetchpriority="high">
    <div class="projet-une-voile" aria-hidden="true"></div>
    <div class="projet-une-texte">
      <p{entree(1)}><a class="lien-clair" href="{lien('/projets/')}" data-zoom>Tous les projets</a></p>
      <h1{entree(2)}>{e(p['titre']).replace('Marche nocturne', 'Marche&nbsp;nocturne')}</h1>
      <p class="projet-services"{entree(3)}>{e(', '.join(p['services']))}, {p['annee']}</p>
    </div>
  </header>
  <div class="par-dessus">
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
  {fin_de_page("Un projet comme celui-ci ?")}
  </div>
</article>
<dialog class="visionneuse" id="visionneuse" aria-label="Visionneuse">
  <div class="v-media"></div>
  <button type="button" class="v-btn v-fermer" aria-label="Fermer">{ICONES["croix"]}</button>
  <button type="button" class="v-btn v-prec" aria-label="Précédent">‹</button>
  <button type="button" class="v-btn v-suiv" aria-label="Suivant">›</button>
  <p class="v-compteur" aria-live="polite"></p>
</dialog>'''
    adresse, une = f"/projets/{slug}/", img_url(m["hero_id"], "jpg", 1200, extra="c_fill,h_630,g_auto").replace("f_auto", "f_jpg")
    lieu = f" à {p['lieu']}" if p.get("lieu") else ""
    oeuvre = {"@type": "CreativeWork", "name": p["titre"], "url": SITE + adresse, "description": p["resume"], "image": une, "inLanguage": "fr",
              "dateCreated": p["annee"], "creator": {"@id": SITE + "/#entreprise"}, "keywords": ", ".join(p["services"])}
    if p.get("lieu"):
        oeuvre["locationCreated"] = {"@type": "Place", "name": p["lieu"]}
    return page(f"{p['titre']} – Pech'tacom", f"{p['resume']} {', '.join(p['services'])}{lieu}, {p['annee']}.", corps, chemin=BASE + "/projets/", adresse=adresse, partage=une,
                donnees=[ENTREPRISE, fil(("Projets", "/projets/"), (p["court"], adresse)), oeuvre], classe="p-projet", progression=True, sur_image=True)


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
    return page("Tim et Chloé, photo, vidéo et graphisme – Pech'tacom",
                "Tim, photographe et vidéaste, et Chloé, directrice artistique : l'équipe de Pech'tacom à Strasbourg. Délais, prix de départ et propriété des fichiers.",
                corps, chemin=BASE + "/equipe/", donnees=[entreprise(), fil(("L'équipe", "/equipe/")), {"@type": "FAQPage", "url": SITE + "/equipe/", "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in C.FAQ]}], classe="p-equipe")


def devis():
    etapes = [
        ("besoin", "De quoi avez-vous besoin ?", ["Des photos", "Des vidéos", "Des photos et des vidéos", "Un site internet", "Un logo, une affiche ou un flyer", "Autre chose"]),
        ("support", "Où seront utilisées ces images ?", ["Sur mon site internet", "Sur mes réseaux sociaux", "Sur les deux", "Sur un support imprimé ou un événement"]),
        ("site", "Avez-vous déjà un site ?", ["Non, pas encore", "Oui, mais il vieillit", "Oui, je veux l'améliorer"]),
        ("profil", "Vous êtes…", ["Une entreprise ou un commerce", "Une association", "Un particulier"]),
        ("delai", "Pour quand ?", ["Ce mois-ci", "Dans 1 à 3 mois", "Pas de date précise"]),
    ]
    # Les étapes « support » et « site » sont la même étape 2 : la réponse à la première question décide laquelle s'affiche.
    POUR = {"support": (2, ' data-pour="images"'), "site": (2, ' data-pour="site" disabled'), "profil": (3, ""), "delai": (4, ""), "besoin": (1, "")}
    total = len(etapes)
    html_etapes = "".join(f'''
  <fieldset class="etape" data-etape="{i}"{pour}{'' if i == 1 else ' hidden'}>
    <legend><span class="compteur">Étape {i} sur {total}</span>{e(q)}</legend>
    <div class="choix">{''.join(f'<label><input type="radio" name="{nom}" value="{e(o)}" required><span>{e(o)}</span></label>' for o in opts)}</div>
    {'' if i == 1 else '<button type="button" class="retour-etape lien-simple">Étape précédente</button>'}
  </fieldset>''' for nom, q, opts in etapes for i, pour in [POUR[nom]])
    corps = f'''
<section class="bloc devis">
  <h1{entree(1)}>Demander un devis</h1>
  <p class="chapo"{entree(2)}>4 questions en un clic, puis vos coordonnées. Devis gratuit et sans engagement.</p>
  <div class="progression" aria-hidden="true"><span style="width:{100/total:.0f}%"></span></div>
  <noscript><p class="erreur">Ce formulaire a besoin de JavaScript. Écrivez-nous à <a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a>.</p></noscript>
  <form id="form-devis" method="post" action="https://api.web3forms.com/submit" novalidate{entree(3)}>
    <input type="hidden" name="access_key" value="c65cbc5b-dbaa-4faa-9e58-1771724d14b2">
    <input type="checkbox" name="botcheck" class="piege" tabindex="-1" autocomplete="off" aria-hidden="true">{html_etapes}
  <fieldset class="etape" data-etape="{total}" hidden>
    <legend><span class="compteur">Étape {total} sur {total}</span>Où peut-on vous envoyer le devis&nbsp;?</legend>
    <p class="aide">Nous utilisons ces informations seulement pour vous répondre. <a href="{lien('/mentions-legales/')}#donnees">En savoir plus</a></p>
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
    return page("Devis photo, vidéo, site ou logo à Strasbourg – Pech'tacom",
                "Demandez un devis gratuit pour vos photos, vidéos, site ou visuels à Strasbourg et dans le Bas-Rhin : 4 questions, réponse sous 48 h, sans engagement.",
                corps, chemin=BASE + "/devis/", donnees=[ENTREPRISE, fil(("Demander un devis", "/devis/"))], classe="p-devis", cta=False)


def mentions():
    L = C.LEGAL
    editeur = [("Site", "pechtacom.fr"), ("Éditeur", L["editeur"]), ("Statut", L["statut"]), ("SIREN", L["siren"]), ("Adresse", L["adresse"]),
               ("Téléphone", L["telephone"]), ("E-mail", C.CONTACT_EMAIL), ("Responsable de la publication", L["responsable"])]
    conservation = f"<p>{e(L['conservation'])}</p>" if L["conservation"] else ""
    corps = f'''
<section class="bloc tete legal">
  <h1{entree(1)}>Mentions légales et confidentialité</h1>
  <h2>Qui édite ce site</h2>
  <dl class="infos">{''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in editeur if v)}</dl>
  <h2>Hébergement</h2>
  <p>GitHub Pages, un service de GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis. Site&nbsp;: <a href="https://pages.github.com/" rel="noopener">pages.github.com</a>.</p>
  <h2 id="donnees">Vos données</h2>
  <p>Quand vous demandez un devis, nous recevons vos réponses, votre numéro de téléphone ou votre adresse e-mail et, si vous les indiquez, votre prénom et votre message. Nous les utilisons seulement pour vous répondre et préparer le devis.</p>
  <p>L'envoi passe par Web3Forms pour la demande de devis et par FormSubmit pour le questionnaire vidéo. Ces deux services nous transmettent votre message par e-mail.</p>
  {conservation}
  <p>Vous pouvez demander à voir, corriger ou supprimer vos données en écrivant à <a href="mailto:{C.CONTACT_EMAIL}">{C.CONTACT_EMAIL}</a>. Si notre réponse ne vous convient pas, vous pouvez vous adresser à la <a href="https://www.cnil.fr/" rel="noopener">CNIL</a>.</p>
  <h2>Cookies</h2>
  <p>Ce site n'utilise ni cookie de suivi, ni publicité, ni outil de mesure d'audience. Votre navigateur garde seulement votre choix de mode clair ou sombre et, le temps de la visite, le lien par lequel vous êtes arrivé.</p>
  <p>Les photos et les vidéos sont chargées depuis Cloudinary. Comme tout hébergeur, Cloudinary et GitHub reçoivent votre adresse IP quand votre navigateur demande une page ou une image.</p>
  <h2>Photos, vidéos et textes</h2>
  <p>Les images et les textes de ce site ne peuvent pas être réutilisés sans l'accord de Pech'tacom ou du client concerné.</p>
</section>'''
    return page("Mentions légales et confidentialité – Pech'tacom", "Éditeur et hébergeur du site pechtacom.fr, utilisation de vos données et cookies.",
                corps, chemin=BASE + "/mentions-legales/", donnees=[fil(("Mentions légales", "/mentions-legales/"))], classe="p-legal", cta=False)


def introuvable():
    corps = f'''
<section class="bloc tete">
  <h1{entree(1)}>Cette page n'existe pas</h1>
  <p class="chapo"{entree(2)}>L'adresse a peut-être changé avec le nouveau site. Voici où aller.</p>
  <p class="actions"{entree(3)}><a class="btn" href="{lien('/projets/')}">Voir nos projets</a> <a class="lien-simple" href="{lien('/')}">Retour à l'accueil</a></p>
</section>'''
    return page("Page introuvable – Pech'tacom", "Cette page n'existe pas ou a changé d'adresse.", corps, chemin=BASE + "/404.html", indexer=False, cta=False)


# ---------- Anciennes adresses ----------
# GitHub Pages ne sait pas faire de redirection 301. Une redirection immédiate dans la page est son équivalent pour Google.
ANCIENNES = {"accueil/index.html": "/", "a-propos/index.html": "/equipe/", "about.html": "/equipe/", "contact/index.html": "/devis/",
             "tarifs/index.html": "/equipe/#questions", "nos-projets/index.html": "/projets/", "v2/index.html": "/", "prestations/index.html": "/#t-services"}


def redirection(vers):
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Cette page a changé d'adresse – Pech'tacom</title>
  <link rel="canonical" href="{SITE}{vers.split('#')[0]}">
  <meta http-equiv="refresh" content="0; url={vers}">
</head>
<body><p>Cette page a changé d'adresse&nbsp;: <a href="{vers}">continuer vers le nouveau site</a>.</p></body>
</html>
'''


def plan():
    pages = ["/", "/projets/", *(f"/projets/{s}/" for s in C.ORDRE), *(f"/prestations/{s}/" for s in C.PRESTATIONS), "/equipe/", "/devis/", "/mentions-legales/"]
    jour = datetime.date.today().isoformat()
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{jour}</lastmod></url>\n" for p in pages) + "</urlset>\n")


def index_recherche():
    r = []
    for s in C.ORDRE:
        p = C.PROJETS[s]
        r.append({"t": p["court"], "d": p["resume"], "u": lien(f"/projets/{s}/"), "k": "Projet",
                  "m": " ".join([p["titre"], p["client"], p.get("lieu") or "", " ".join(p["services"]), " ".join(p["texte"])])})
    r += [
        {"t": "L'équipe", "d": "Tim, photographe et vidéaste, et Chloé, directrice artistique.", "u": lien("/equipe/"), "k": "Page", "m": "tim chloé équipe à propos qui sommes-nous"},
        *({"t": p["nom"], "d": p["carte"], "u": lien(f"/prestations/{s}/"), "k": "Prestation", "m": " ".join([p["titre"], p["accroche"], p["texte"], p["seo"]])} for s, p in C.PRESTATIONS.items()),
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
    # À la racine, /assets contient aussi des fichiers partagés (intro, favicon, questionnaire) : on ne le vide pas.
    for d in ("projets", "prestations", "equipe", "devis", "mentions-legales", *(() if EN_LIGNE else ("assets",))):
        shutil.rmtree(SORTIE / d, ignore_errors=True)
    ecrire("index.html", accueil())
    ecrire("projets/index.html", projets())
    for i, s in enumerate(C.ORDRE):
        ecrire(f"projets/{s}/index.html", projet(s, C.ORDRE[(i + 1) % len(C.ORDRE)]))
    for s in C.PRESTATIONS:
        ecrire(f"prestations/{s}/index.html", prestation(s))
    ecrire("equipe/index.html", equipe())
    ecrire("devis/index.html", devis())
    ecrire("mentions-legales/index.html", mentions())
    ecrire("404.html", introuvable())
    ecrire("assets/recherche.json", index_recherche())
    if EN_LIGNE:
        for ancienne, vers in ANCIENNES.items():
            ecrire(ancienne, redirection(vers))
        for s in C.ORDRE:
            ecrire(f"nos-projets/{s}.html", redirection(f"/projets/{s}/"))
        ecrire("sitemap.xml", plan())
        # Tous les robots sont admis, y compris ceux des IA (ChatGPT, Claude, Perplexity, Gemini) : le site veut être trouvé et cité.
        ecrire("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
        for f in (ICI / "partage").iterdir():
            shutil.copy(f, SORTIE / "assets" / f.name)
    for f in ("site.css", "site.js"):
        shutil.copy(ICI / f, SORTIE / "assets" / f)
    shutil.copytree(ICI / "fonts", SORTIE / "assets" / "fonts", dirs_exist_ok=True)
    shutil.copytree(ICI / "logos", SORTIE / "assets" / "logos", dirs_exist_ok=True)
    shutil.copytree(ICI / "prestations", SORTIE / "assets" / "prestations", dirs_exist_ok=True)
    shutil.copytree(ICI / "equipe", SORTIE / "assets" / "equipe", dirs_exist_ok=True)
    print("Pages générées dans", SORTIE)


if __name__ == "__main__":
    main()
