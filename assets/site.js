/* Pech'tacom — nouvelle version.
   En-tête, menu mobile, recherche, mode sombre, copier, retour en haut, vidéo d'accueil,
   carrousel cylindrique, filtres, visionneuse, parcours de devis, suivi UTM. */
(function (demarrer) {
  // Pendant l'animation entre deux pages, on attend : démarrer ici la ferait saccader.
  if (window.ptFin) window.ptFin.then(demarrer, demarrer); else demarrer();
})(function () {
  'use strict';

  var doc = document.documentElement;
  var calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var mobile = matchMedia('(max-width: 768px)');
  var BASE = document.body.dataset.base || '';
  var annonce = document.querySelector('.annonce');
  function dire(t) { if (!annonce) return; annonce.textContent = ''; setTimeout(function () { annonce.textContent = t; }, 50); }
  function $$(s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); }

  /* ---------- Suivi UTM : gardé pour la visite, envoyé avec la demande de devis ---------- */
  try {
    var params = new URLSearchParams(location.search), utm = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(function (k) { if (params.get(k)) utm[k] = params.get(k).slice(0, 100); });
    if (Object.keys(utm).length) sessionStorage.setItem('pt-utm', JSON.stringify(utm));
  } catch (e) {}

  /* ---------- Images : la lueur du squelette laisse la place à l'image ---------- */
  $$('.attente img').forEach(function (img) {
    function pret() { img.parentNode.classList.add('charge'); }
    if (img.complete && img.naturalWidth) pret();
    else { img.addEventListener('load', pret); img.addEventListener('error', pret); }
  });

  /* ---------- En-tête : fond plein après le haut de page, caché quand on descend sur mobile ---------- */
  var entete = document.querySelector('.entete'), menu = document.getElementById('menu-mobile');
  var haut = document.querySelector('.haut'), prog = document.querySelector('.progression-lecture span');
  var dernierY = scrollY, attente = false;
  function surDefilement() {
    attente = false;
    var y = scrollY, ouvert = (menu && !menu.hidden) || document.querySelector('.recherche.ouverte');
    entete.classList.toggle('solide', y > 40);
    entete.classList.toggle('ombre', y > 10);
    if (mobile.matches && !ouvert && y > 160 && y > dernierY + 4) entete.classList.add('cache');
    else if (y < dernierY - 4 || y < 160 || ouvert) entete.classList.remove('cache');
    dernierY = y;
    if (haut) haut.classList.toggle('visible', y > innerHeight * 1.5);
    if (prog) {
      var max = document.documentElement.scrollHeight - innerHeight;
      prog.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, y / max) : 0) + ')';
    }
  }
  addEventListener('scroll', function () { if (!attente) { attente = true; requestAnimationFrame(surDefilement); } }, { passive: true });
  surDefilement();
  if (haut) haut.addEventListener('click', function (ev) {
    ev.preventDefault();
    scrollTo({ top: 0, behavior: calme ? 'auto' : 'smooth' });
    var cible = document.getElementById('contenu'); cible.setAttribute('tabindex', '-1'); cible.focus({ preventScroll: true });
  });

  /* ---------- Effets au défilement ----------
     Le premier écran reste en place pendant que la page blanche passe par-dessus ;
     les blocs montent à leur arrivée, le milieu d'abord, puis la gauche, puis la droite. */
  var dessous = document.querySelector('.dessous-page'), dessus = document.querySelector('.par-dessus');
  var pied = document.querySelector('.pied'), corps = document.getElementById('contenu'), couvert = false;
  if (!calme) {
    doc.classList.add('effets');
    if (dessous && dessus) {
      var attenteC = false, hDessous = 1;
      var mesurerC = function () {
        hDessous = dessous.offsetHeight;
        // Écran plus petit que le visuel : on le laisse défiler jusqu'à son bas avant de le figer.
        dessous.style.setProperty('--colle', Math.min(0, innerHeight - hDessous) + 'px');
        couvrir();
      };
      var couvrir = function () {
        attenteC = false;
        var c = Math.min(1, Math.max(0, 1 - dessus.getBoundingClientRect().top / Math.min(hDessous, innerHeight)));
        dessous.style.setProperty('--c', c.toFixed(3));
        if ((c >= 1) !== couvert) {
          couvert = c >= 1; dessous.classList.toggle('couvert', couvert);
          // Vidéo entièrement cachée : on l'arrête, puis on la relance au retour.
          var vd = dessous.querySelector('video');
          if (vd && vd.currentSrc && !dessous.classList.contains('en-pause')) { if (couvert) vd.pause(); else vd.play().catch(function () {}); }
        }
      };
      addEventListener('scroll', function () { if (!attenteC) { attenteC = true; requestAnimationFrame(couvrir); } }, { passive: true });
      addEventListener('resize', mesurerC); mesurerC();
      // Au clavier : un lien caché sous la page blanche redevient visible.
      dessous.addEventListener('focusin', function (ev) { if (ev.target.getBoundingClientRect().bottom > dessus.getBoundingClientRect().top) scrollTo({ top: 0 }); });
    }
    if (pied) pied.addEventListener('focusin', function (ev) {
      if (getComputedStyle(pied).position === 'sticky' && ev.target.getBoundingClientRect().top < corps.getBoundingClientRect().bottom) scrollTo({ top: doc.scrollHeight });
    });
    if ('IntersectionObserver' in window) {
      var monter = new IntersectionObserver(function (entrees) {
        var lot = entrees.filter(function (en) { return en.isIntersecting; }).map(function (en) {
          var r = en.boundingClientRect, x = r.left + r.width / 2 - innerWidth / 2;
          return { el: en.target, y: Math.round(r.top / 40), d: Math.abs(x) < innerWidth * 0.08 ? 0 : x < 0 ? 1 : 2, x: Math.abs(x) };
        }).sort(function (a, b) { return a.y - b.y || a.d - b.d || a.x - b.x; });
        lot.forEach(function (o, k) {
          monter.unobserve(o.el);
          o.el.style.setProperty('--rang', Math.min(k, 6) * 90 + 'ms');
          o.el.classList.add('monte'); void o.el.offsetWidth; o.el.classList.remove('bas');
          setTimeout(function () { o.el.classList.remove('monte'); o.el.style.removeProperty('--rang'); }, 1600);
        });
      }, { rootMargin: '0px 0px -6% 0px' });
      $$('.services li, .problemes li, .vignette, .duo li, .portraits li, .galerie li, .titre-ligne, .bloc > h2, .equipe-grille > div, .faq details, .suivant, .fin > *').forEach(function (el) {
        if (el.getBoundingClientRect().top < innerHeight) return;   // déjà à l'écran : on n'y touche pas
        el.removeAttribute('data-entree'); el.classList.add('bas'); monter.observe(el);
      });
    }
  }

  /* ---------- Menu mobile : il sort du bouton qui l'ouvre ---------- */
  var btnMenu = document.querySelector('.btn-menu');
  function fermerMenu(rendreFocus) {
    if (!menu || menu.hidden) return;
    menu.hidden = true; btnMenu.setAttribute('aria-expanded', 'false'); btnMenu.setAttribute('aria-label', 'Ouvrir le menu');
    if (rendreFocus) btnMenu.focus();
  }
  if (btnMenu && menu) {
    btnMenu.addEventListener('click', function () {
      if (!menu.hidden) return fermerMenu(false);
      fermerRecherche(false);
      menu.hidden = false; btnMenu.setAttribute('aria-expanded', 'true'); btnMenu.setAttribute('aria-label', 'Fermer le menu');
      entete.classList.remove('cache'); entete.classList.add('solide');
      menu.querySelector('a').focus();
    });
    document.addEventListener('click', function (ev) { if (!menu.hidden && !menu.contains(ev.target) && !btnMenu.contains(ev.target)) fermerMenu(false); });
    mobile.addEventListener('change', function () { fermerMenu(false); });
  }

  /* ---------- Mode sombre : seulement sur demande, choix mémorisé ---------- */
  var btnsTheme = $$('.btn-theme');
  function majTheme() {
    var sombre = doc.dataset.theme === 'sombre';
    btnsTheme.forEach(function (b) {
      b.setAttribute('aria-pressed', sombre ? 'true' : 'false');
      var t = b.querySelector('span'); if (t) t.textContent = sombre ? 'Mode clair' : 'Mode sombre';
    });
  }
  btnsTheme.forEach(function (b) {
    b.addEventListener('click', function () {
      var sombre = doc.dataset.theme !== 'sombre';
      if (sombre) doc.dataset.theme = 'sombre'; else delete doc.dataset.theme;
      try { localStorage.setItem('pt-theme', sombre ? 'sombre' : 'clair'); } catch (e) {}
      majTheme(); dire(sombre ? 'Mode sombre activé' : 'Mode clair activé');
    });
  });
  majTheme();

  /* ---------- Recherche : la loupe se déroule en champ ---------- */
  var rech = document.querySelector('.recherche'), index = null;
  var btnRech = rech && rech.querySelector('.btn-recherche'), zoneRech = rech && rech.querySelector('.zone-recherche');
  var champRech = rech && rech.querySelector('input'), liste = rech && rech.querySelector('.resultats');
  function normal(t) { return (t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
  function echapper(t) { return t.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function chercher() {
    var q = normal(champRech.value.trim());
    if (!q) { liste.innerHTML = ''; return; }
    if (!index) { liste.innerHTML = '<li class="rien">Chargement…</li>'; return; }
    var mots = q.split(/\s+/), res = [];
    index.forEach(function (it) {
      var titre = normal(it.t), tout = titre + ' ' + normal(it.d) + ' ' + normal(it.m), score = 0;
      for (var k = 0; k < mots.length; k++) {
        if (tout.indexOf(mots[k]) === -1) return;
        score += titre.indexOf(mots[k]) !== -1 ? 3 : 1;
      }
      if (it.k === 'Projet') score += 0.5;
      res.push({ it: it, s: score });
    });
    res.sort(function (a, b) { return b.s - a.s; });
    liste.innerHTML = res.length ? res.slice(0, 7).map(function (r) {
      return '<li><a href="' + r.it.u + '"><strong>' + echapper(r.it.t) + '</strong><span>' + r.it.k + ' : ' + echapper(r.it.d) + '</span></a></li>';
    }).join('') : '<li class="rien">Aucun résultat pour « ' + echapper(champRech.value.trim()) + ' ». Essayez « drone », « vidéo » ou « Strasbourg ».</li>';
  }
  function ouvrirRecherche() {
    fermerMenu(false);
    zoneRech.hidden = false; rech.classList.add('ouverte'); btnRech.setAttribute('aria-expanded', 'true');
    entete.classList.remove('cache');
    champRech.focus();
    if (!index) fetch(BASE + '/assets/recherche.json').then(function (r) { return r.json(); }).then(function (d) { index = d; chercher(); }).catch(function () {
      index = []; liste.innerHTML = '<li class="rien">La recherche n\'a pas pu se charger. Rechargez la page.</li>';
    });
  }
  function fermerRecherche(rendreFocus) {
    if (!rech || zoneRech.hidden) return;
    zoneRech.hidden = true; rech.classList.remove('ouverte'); btnRech.setAttribute('aria-expanded', 'false');
    if (rendreFocus) btnRech.focus();
  }
  if (rech) {
    btnRech.addEventListener('click', function () { if (zoneRech.hidden) ouvrirRecherche(); else fermerRecherche(true); });
    rech.querySelector('.fermer-recherche').addEventListener('click', function () { champRech.value = ''; liste.innerHTML = ''; fermerRecherche(true); });
    champRech.addEventListener('input', chercher);
    champRech.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowDown') { var a = liste.querySelector('a'); if (a) { ev.preventDefault(); a.focus(); } }
      if (ev.key === 'Enter') { var p = liste.querySelector('a'); if (p) { ev.preventDefault(); p.click(); } }
    });
    liste.addEventListener('keydown', function (ev) {
      var liens = $$('a', liste), n = liens.indexOf(document.activeElement);
      if (ev.key === 'ArrowDown' && n < liens.length - 1) { ev.preventDefault(); liens[n + 1].focus(); }
      if (ev.key === 'ArrowUp') { ev.preventDefault(); (n > 0 ? liens[n - 1] : champRech).focus(); }
    });
    document.addEventListener('click', function (ev) { if (!rech.contains(ev.target)) fermerRecherche(false); });
  }
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    if (rech && !zoneRech.hidden) fermerRecherche(true);
    if (menu && !menu.hidden) fermerMenu(true);
  });

  /* ---------- Bouton « Copier » l'adresse e-mail ---------- */
  var COCHE = '<svg class="coche" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  $$('.copier').forEach(function (b) {
    var origine = b.innerHTML;
    b.addEventListener('click', function () {
      var texte = b.dataset.copier;
      function ok() {
        b.classList.add('ok'); b.innerHTML = COCHE + '<span>Copié</span>'; dire('Adresse e-mail copiée');
        clearTimeout(b._t); b._t = setTimeout(function () { b.classList.remove('ok'); b.innerHTML = origine; }, 2200);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(texte).then(ok, function () { location.href = 'mailto:' + texte; });
      else location.href = 'mailto:' + texte;
    });
  });

  /* ---------- Clic vers la liste des projets : l'écran « zoom sur les projets » s'affichera à l'arrivée ---------- */
  // Pas d'écran sur une connexion lente ou en mode économie de données : les photos n'auraient pas le temps d'arriver.
  var lent = (function () { var c = navigator.connection; return !!(c && (c.saveData || /(^|-)(2g|3g)$/.test(c.effectiveType || '') || (c.downlink && c.downlink < 2))); })();
  $$('a[data-zoom]').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      if (calme || lent || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button !== 0) return;
      if (location.pathname === new URL(a.href).pathname) return;
      try { sessionStorage.setItem('pt-zoom', '1'); } catch (e) {}
    });
  });

  /* ---------- Bouton fixe mobile : visible seulement si aucun autre bouton « Demander un devis » n'est à l'écran ---------- */
  var barreMobile = document.querySelector('.cta-mobile');
  if (barreMobile && 'IntersectionObserver' in window) {
    var visibles = new Set();
    var obs = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (en) { if (en.isIntersecting) visibles.add(en.target); else visibles.delete(en.target); });
      barreMobile.classList.toggle('visible', visibles.size === 0 && scrollY > 200);
    });
    $$('main .btn').forEach(function (b) { obs.observe(b); });
    addEventListener('scroll', function () { if (visibles.size === 0) barreMobile.classList.toggle('visible', scrollY > 200); }, { passive: true });
  } else if (barreMobile) { barreMobile.classList.add('visible'); }

  /* ---------- Accueil : vidéo du premier écran (après l'image), avec un bouton pause ---------- */
  var hero = document.querySelector('.hero-moderne'), hv = document.querySelector('.hero-video');
  var economie = navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));
  if (hv && !calme && !economie) {
    var m = mobile.matches;
    hv.innerHTML = '<source src="' + (m ? hv.dataset.webmMobile : hv.dataset.webm) + '" type="video/webm"><source src="' + (m ? hv.dataset.mp4Mobile : hv.dataset.mp4) + '" type="video/mp4">';
    hv.addEventListener('playing', function () { hv.classList.add('joue'); });
    var lancer = function () { hv.load(); if (couvert) return; var p = hv.play(); if (p && p.catch) p.catch(function () {}); };
    if (document.readyState === 'complete') lancer(); else addEventListener('load', lancer);
  }
  /* ---------- Prestation vidéo : l'image s'anime une fois la page posée, et s'arrête hors de l'écran ---------- */
  var film = document.querySelector('.presta-image video');
  if (film && !calme && !economie) {
    var fb = film.parentNode.querySelector('.presta-pause'), voulu = true, enVue = true, fm = mobile.matches;
    var suivreFilm = function () { if (voulu && enVue) { var q = film.play(); if (q && q.catch) q.catch(function () {}); } else film.pause(); };
    film.addEventListener('playing', function () { film.classList.add('joue'); fb.hidden = false; });
    fb.addEventListener('click', function () {
      voulu = !voulu; fb.classList.toggle('arret', !voulu);
      fb.setAttribute('aria-label', voulu ? 'Mettre la vidéo en pause' : 'Relancer la vidéo'); suivreFilm();
    });
    var lancerFilm = function () {
      setTimeout(function () {
        film.innerHTML = '<source src="' + (fm ? film.dataset.webmMobile : film.dataset.webm) + '" type="video/webm"><source src="' + (fm ? film.dataset.mp4Mobile : film.dataset.mp4) + '" type="video/mp4">';
        film.load();
        new IntersectionObserver(function (es) { enVue = es[es.length - 1].isIntersecting; suivreFilm(); }, { threshold: 0.15 }).observe(film);
      }, 750);   // après l'agrandissement de l'icône
    };
    if (document.readyState === 'complete') lancerFilm(); else addEventListener('load', lancerFilm);
  }
  var btnPause = document.querySelector('.btn-pause');
  if (btnPause && hero) btnPause.addEventListener('click', function () {
    var pause = !hero.classList.contains('en-pause');
    hero.classList.toggle('en-pause', pause);
    btnPause.setAttribute('aria-label', pause ? 'Relancer la vidéo et le défilement' : 'Mettre en pause la vidéo et le défilement');
    if (hv && hv.currentSrc) { if (pause) hv.pause(); else hv.play().catch(function () {}); }
  });

  /* ---------- Carrousel cylindrique ----------
     Il tourne en continu. Il ne s'arrête que pendant qu'on le fait glisser (clic gauche maintenu),
     quand le clavier est dedans, ou avec le bouton « Arrêter la rotation ».
     Au survol, l'image visée grossit et les autres s'assombrissent.
     Les cartes montent avec le défilement : celle du milieu d'abord, puis la gauche, puis la droite.
     Elles restent posées sur un arc : celle qui quitte le milieu redescend un peu.
     À la sortie, le carrousel reste en place : les cartes s'envolent dans le même ordre pendant que la partie
     suivante passe par-dessus. En remontant, tout se rejoue à l'envers. */
  var cyl = document.querySelector('.cylindre');
  if (cyl) {
    var anneau = cyl.querySelector('.anneau'), items = $$('li', anneau), n = items.length, pas = 360 / n;
    var legende = document.querySelector('.cylindre-legende'), btnStop = document.querySelector('.pause-cylindre');
    var CROISIERE = -9;                     // degrés par seconde
    var angle = 0, v = 0, cible = null, saisi = false, glisse = false, x0 = 0, a0 = 0, xPrec = 0, tPrec = 0, tAvant = 0;
    var visible = false, clavier = false, arret = calme, boucle = null, legPrec = -1, vise = null, px = 0, py = 0, dedans = false;
    var degParPx = function () { return mobile.matches ? 0.45 : 0.28; };

    var section = cyl.closest('section'), apres = section.nextElementSibling, cache = false, montee = 1, sortie = 0, hCarte = 0, hCyl = 0;
    function borner(x) { return Math.min(1, Math.max(0, x)); }
    // Avancement de l'arrivée et du départ (0 à 1) selon la place du carrousel à l'écran.
    // Entre les deux, les cartes restent posées le temps d'être regardées.
    function viserMontee() {
      if (calme) return [1, 0];
      var vh = innerHeight, y = cyl.getBoundingClientRect().top, debut = vh * 0.94, fin = Math.min(vh - hCyl - 50, vh * 0.36, debut - 160);
      // Part du carrousel déjà recouverte par la partie suivante (elle est sous le texte à 0, en haut des cartes à 1).
      var bas = section.getBoundingClientRect().bottom, part = (bas - apres.getBoundingClientRect().top) / (bas - y);
      cache = part >= 1;
      return [borner((debut - y) / (debut - fin)), borner((part - 0.03) / 0.77)];
    }
    function mesurerCyl() {
      hCyl = cyl.offsetHeight; hCarte = anneau.offsetHeight;
      section.style.setProperty('--colle', Math.min(0, innerHeight - section.offsetHeight) + 'px');
    }
    function poserCartes() {
      if (calme) return;
      for (var j = 0; j < n; j++) {
        var th = ((j * pas + angle) % 360 + 540) % 360 - 180, a = Math.abs(th), s = Math.sin(Math.min(a, 90) * Math.PI / 180);
        var retard = Math.min(1, a / pas) * (th < 0 ? 0.2 : 0.4) + Math.min(1, Math.max(0, a - pas) / pas) * 0.1;
        var m = 1 - Math.pow(1 - borner((montee - retard) / 0.5), 3), d = Math.pow(borner((sortie - retard) / 0.5), 2);
        items[j].style.setProperty('--y', ((1 - m) * hCarte * 1.15 + s * s * hCarte * 0.22 - d * hCarte * 1.1).toFixed(1) + 'px');
        items[j].style.opacity = (Math.min(1, m * 2.5) * (1 - borner((d - 0.25) / 0.75))).toFixed(2);
      }
      section.style.setProperty('--parti', borner(sortie * 4).toFixed(2));
      section.style.setProperty('--texte-vu', borner((montee - 0.7) / 0.3).toFixed(2));
    }

    function devant() { var k = Math.round(-angle / pas) % n; return k < 0 ? k + n : k; }
    function majLegende() {
      var k = vise ? items.indexOf(vise) : devant(); if (k === legPrec) return; legPrec = k;
      var a = items[k].querySelector('a');
      legende.innerHTML = '<a href="' + a.getAttribute('href') + '">' + echapper(a.dataset.nom) + '</a><span>' + echapper(a.dataset.resume) + '</span>';
      legende.classList.remove('change'); void legende.offsetWidth; legende.classList.add('change');
      var f = devant(); items.forEach(function (li, j) { li.querySelector('a').tabIndex = j === f ? 0 : -1; });
    }
    function viser() {
      var li = null;
      if (dedans && !glisse) { var el = document.elementFromPoint(px, py); li = el && el.closest ? el.closest('.anneau li') : null; }
      if (li === vise) return;
      if (vise) vise.firstElementChild.classList.remove('vise');
      vise = li;
      if (li) li.firstElementChild.classList.add('vise');
      cyl.classList.toggle('vise-actif', !!li);
      majLegende();
    }
    function dessiner() { anneau.style.setProperty('--angle', angle + 'deg'); poserCartes(); majLegende(); }
    function enMarche() { return !(arret || clavier); }
    function tourner(t) {
      boucle = null;
      var dt = tAvant ? Math.min(0.05, (t - tAvant) / 1000) : 1 / 60; tAvant = t;
      if (!glisse) {
        if (cible !== null) {
          var d = cible - angle; angle += d * (1 - Math.exp(-dt * 10)); v = 0;
          if (Math.abs(d) < 0.05) { angle = cible; cible = null; }
        } else {
          var but = enMarche() ? CROISIERE : 0;
          v += (but - v) * (1 - Math.exp(-dt * 1.8));   // l'élan du lancer se fond dans la rotation
          if (Math.abs(v - but) < 0.02) v = but;
          angle += v * dt;
        }
      }
      var but2 = viserMontee(), suit = 1 - Math.exp(-dt * 9);
      montee += (but2[0] - montee) * suit; if (Math.abs(but2[0] - montee) < 0.002) montee = but2[0];
      sortie += (but2[1] - sortie) * suit; if (Math.abs(but2[1] - sortie) < 0.002) sortie = but2[1];
      dessiner(); viser();
      if (visible && !(cache && sortie === 1) && (glisse || cible !== null || v !== 0 || montee !== but2[0] || sortie !== but2[1] || enMarche())) boucle = requestAnimationFrame(tourner);
      else tAvant = 0;
    }
    function relancer() { if (!boucle && visible) boucle = requestAnimationFrame(tourner); }
    function allerA(k) {
      var base = -k * pas, tours = Math.round((angle - base) / 360);
      cible = base + tours * 360; v = 0; relancer();
    }

    new IntersectionObserver(function (e) { visible = e[0].isIntersecting; if (visible) relancer(); }).observe(cyl);
    cyl.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') { dedans = true; px = ev.clientX; py = ev.clientY; viser(); } });
    cyl.addEventListener('pointerleave', function () { dedans = false; viser(); });
    cyl.addEventListener('pointerdown', function (ev) {
      if (ev.button !== 0) return;
      saisi = true; glisse = false; x0 = xPrec = ev.clientX; tPrec = performance.now();
    });
    cyl.addEventListener('pointermove', function (ev) {
      if (ev.pointerType === 'mouse') { dedans = true; px = ev.clientX; py = ev.clientY; if (!boucle) viser(); }
      if (!saisi) return;
      if (!glisse) {
        if (Math.abs(ev.clientX - x0) <= 6) return;
        glisse = true; x0 = xPrec = ev.clientX; a0 = angle; v = 0; cible = null; tPrec = performance.now();
        cyl.classList.add('saisi'); viser();
        try { cyl.setPointerCapture(ev.pointerId); } catch (e) {}
      }
      var t = performance.now(), dts = Math.max(0.008, (t - tPrec) / 1000);
      angle = a0 + (ev.clientX - x0) * degParPx();
      v = v * 0.3 + ((ev.clientX - xPrec) * degParPx() / dts) * 0.7;
      xPrec = ev.clientX; tPrec = t; relancer();
    });
    function lacher() {
      if (!saisi) return;
      saisi = false;
      if (glisse) {
        if (performance.now() - tPrec > 80) v = 0;   // relâché sans élan
        v = Math.max(-500, Math.min(500, v));
        cyl.classList.remove('saisi');
        setTimeout(function () { glisse = false; }, 0);
      }
      relancer();
    }
    cyl.addEventListener('pointerup', lacher);
    cyl.addEventListener('pointercancel', lacher);
    cyl.addEventListener('click', function (ev) { if (glisse) { ev.preventDefault(); ev.stopPropagation(); glisse = false; } }, true);
    cyl.addEventListener('dragstart', function (ev) { ev.preventDefault(); });
    cyl.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') {
        ev.preventDefault(); var k = devant() + (ev.key === 'ArrowRight' ? 1 : -1);
        allerA((k + n) % n);
        setTimeout(function () { if (cyl.contains(document.activeElement)) items[devant()].querySelector('a').focus({ preventScroll: true }); }, 450);
      }
    });
    // Au clavier seulement (pas au clic) : la rotation s'arrête et l'image qui a le focus vient devant.
    cyl.addEventListener('focusin', function (ev) {
      var vu = true; try { vu = ev.target.matches(':focus-visible'); } catch (e) {}
      if (!vu) return;
      clavier = true;
      var li = ev.target.closest('li'); if (li) { var k = items.indexOf(li); if (k !== devant()) allerA(k); }
    });
    // Au clavier : un lien du carrousel caché sous la partie suivante redevient visible.
    section.addEventListener('focusin', function (ev) {
      if (!calme && ev.target.getBoundingClientRect().bottom > apres.getBoundingClientRect().top) scrollTo({ top: section.parentNode.getBoundingClientRect().top + scrollY });
    });
    cyl.addEventListener('focusout', function () { if (clavier) { clavier = false; relancer(); } });
    if (btnStop) btnStop.addEventListener('click', function () {
      arret = !arret; btnStop.textContent = arret ? 'Relancer la rotation' : 'Arrêter la rotation';
      relancer();
    });
    mesurerCyl(); var depuis = viserMontee(); montee = depuis[0]; sortie = depuis[1];
    addEventListener('resize', function () { mesurerCyl(); relancer(); });
    addEventListener('scroll', relancer, { passive: true });
    dessiner();
  }

  /* ---------- Comment se passe un projet : la courbe avance avec le défilement ---------- */
  var parcours = document.querySelector('.parcours');
  if (parcours) {
    var etapesP = $$('.parcours-etapes li', parcours), olP = parcours.querySelector('.parcours-etapes');
    var masqueH = parcours.querySelector('.masque-h'), masqueV = parcours.querySelector('.masque-v');
    var svgV = parcours.querySelector('.courbe-v'), traitsV = $$('.courbe-v path', parcours);
    var grand = matchMedia('(min-width: 1025px) and (min-height: 700px)');
    var xs = etapesP.map(function (li) { return parseFloat(li.style.getPropertyValue('--x')); });
    var ysV = [], hV = 0, montre = -1, rafP = null;

    // Version verticale : la ligne passe par chaque étape en ondulant.
    function tracerV() {
      hV = olP.offsetHeight;
      ysV = etapesP.map(function (li) { return li.offsetTop + 22; });
      var d = 'M28 0', y0 = 0, sens = 1;
      ysV.concat([hV]).forEach(function (y) {
        var dy = y - y0;
        d += ' C' + (28 + sens * 18) + ' ' + (y0 + dy * 0.35).toFixed(1) + ' ' + (28 - sens * 18) + ' ' + (y0 + dy * 0.65).toFixed(1) + ' 28 ' + y;
        y0 = y; sens = -sens;
      });
      svgV.setAttribute('viewBox', '0 0 56 ' + hV);
      traitsV.forEach(function (p) { p.setAttribute('d', d); });
    }
    // Où en est le tracé : abscisse (0 à 1200) sur grand écran, hauteur en pixels sinon.
    function mesurer() {
      var vh = innerHeight;
      if (grand.matches) {
        var r = parcours.getBoundingClientRect(), debut = vh * 0.55, fin = vh - r.height;
        var p = Math.min(1, Math.max(0, (debut - r.top) / (debut - fin)));
        var P = [0, 0.1, 0.36, 0.62, 0.86, 1], X = [0, xs[0] + 8, xs[1] + 8, xs[2] + 8, xs[3] + 8, 1200];
        for (var i = 1; i < P.length; i++) if (p <= P[i]) return X[i - 1] + (X[i] - X[i - 1]) * (p - P[i - 1]) / (P[i] - P[i - 1]);
        return 1200;
      }
      return Math.min(hV, Math.max(0, vh * 0.7 - olP.getBoundingClientRect().top));
    }
    function dessinerP() {
      var g = grand.matches;
      if (g) masqueH.setAttribute('width', montre + 20); else masqueV.setAttribute('height', montre);
      etapesP.forEach(function (li, k) { li.classList.toggle('atteinte', montre >= (g ? xs[k] : ysV[k]) - 1); });
    }
    function animerP() {
      rafP = null;
      var c = mesurer();
      montre = montre < 0 ? c : montre + (c - montre) * 0.14;
      if (Math.abs(c - montre) < 0.5) montre = c;
      dessinerP();
      if (montre !== c) rafP = requestAnimationFrame(animerP);
    }
    function planP() { if (!rafP) rafP = requestAnimationFrame(animerP); }
    tracerV();
    if (calme) {
      etapesP.forEach(function (li) { li.classList.add('atteinte'); });
    } else {
      montre = -1; planP();
      addEventListener('scroll', planP, { passive: true });
      var redim = function () { tracerV(); montre = -1; planP(); };
      addEventListener('resize', redim);
      if (grand.addEventListener) grand.addEventListener('change', redim);
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(redim);
    }
  }

  /* ---------- Filtres de la page Projets ---------- */
  var filtres = $$('.filtre');
  if (filtres.length) {
    var vignettes = $$('#liste-projets .vignette'), vide = document.querySelector('.vide');
    filtres.forEach(function (b) {
      b.addEventListener('click', function () {
        var f = b.dataset.filtre, nb = 0;
        filtres.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        vignettes.forEach(function (v) {
          var ok = f === 'tout' || v.dataset.cats.split(' ').indexOf(f) !== -1;
          v.hidden = !ok; v.classList.remove('filtree', 'bas', 'monte');
          if (ok) { nb++; v.removeAttribute('data-entree'); if (!calme) { void v.offsetWidth; v.classList.add('filtree'); v.style.animationDelay = (nb - 1) * 50 + 'ms'; } }
        });
        if (vide) vide.hidden = nb > 0;
        dire(nb + (nb > 1 ? ' projets affichés' : ' projet affiché'));
      });
    });
  }

  /* ---------- Visionneuse des galeries ---------- */
  var dlg = document.getElementById('visionneuse');
  if (dlg && dlg.showModal) {
    var medias = $$('.galerie .media');
    var zone = dlg.querySelector('.v-media'), compteur = dlg.querySelector('.v-compteur'), i = 0, depart = null;
    function montrer(k) {
      i = (k + medias.length) % medias.length;
      var md = medias[i];
      zone.innerHTML = '';
      if (md.dataset.type === 'video') {
        var v = document.createElement('video');
        v.controls = true; v.autoplay = true; v.playsInline = true;
        v.innerHTML = '<source src="' + md.dataset.webm + '" type="video/webm"><source src="' + md.dataset.mp4 + '" type="video/mp4">';
        zone.appendChild(v);
      } else {
        var img = document.createElement('img');
        img.src = md.dataset.src; img.alt = md.querySelector('img').alt;
        zone.appendChild(img);
      }
      compteur.textContent = (i + 1) + ' / ' + medias.length;
    }
    medias.forEach(function (md, k) { md.addEventListener('click', function () { montrer(k); dlg.showModal(); }); });
    dlg.querySelector('.v-fermer').addEventListener('click', function () { dlg.close(); });
    dlg.querySelector('.v-prec').addEventListener('click', function () { montrer(i - 1); });
    dlg.querySelector('.v-suiv').addEventListener('click', function () { montrer(i + 1); });
    dlg.addEventListener('close', function () { if (dlg.open) return; zone.innerHTML = ''; medias[i].focus(); });
    dlg.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowLeft') montrer(i - 1);
      if (ev.key === 'ArrowRight') montrer(i + 1);
    });
    dlg.addEventListener('click', function (ev) { if (ev.target === dlg || ev.target === zone) dlg.close(); });
    dlg.addEventListener('touchstart', function (ev) { depart = ev.touches[0].clientX; }, { passive: true });
    dlg.addEventListener('touchend', function (ev) {
      if (depart === null) return;
      var dx = ev.changedTouches[0].clientX - depart; depart = null;
      if (Math.abs(dx) > 50) montrer(dx < 0 ? i + 1 : i - 1);
    });
  }

  /* ---------- Parcours de devis : une question par écran ---------- */
  var form = document.getElementById('form-devis');
  if (form) {
    var toutes = $$('.etape', form), etapes = toutes.filter(function (f) { return !f.disabled; }), barre = document.querySelector('.progression span');
    var champ = document.getElementById('contact'), erreurContact = document.getElementById('contact-erreur');
    var erreurEnvoi = document.getElementById('envoi-erreur'), courante = 0;
    var LIBELLES = { besoin: 'Besoin', site: 'Site actuel', support: 'Utilisation', profil: 'Vous êtes', delai: 'Pour quand', contact: 'Contact', prenom: 'Prénom', message: 'Message' };

    // Place la question et ses réponses au milieu de l'écran, sous l'en-tête. Trop haute pour l'écran : on part de son début.
    var ligne = document.querySelector('.progression');
    function centrer(bloc) {
      var haut = (ligne.offsetParent ? ligne : bloc).getBoundingClientRect().top, bas = bloc.getBoundingClientRect().bottom;
      var tete = entete.offsetHeight;
      // Sur mobile, l'en-tête se cache quand on descend : un bloc haut peut prendre sa place.
      if (mobile.matches && bloc !== document.getElementById('merci') && bas - haut > innerHeight - tete - 32) tete = 0;
      var place = innerHeight - tete;
      var marge = Math.max(16, (place - (bas - haut)) / 2);
      scrollTo({ top: Math.max(0, scrollY + haut - tete - marge), behavior: calme ? 'auto' : 'smooth' });
    }
    // La question 2 dépend de la première réponse : un site internet, ou des images et des visuels.
    function suivreBesoin() {
      var b = form.querySelector('[name=besoin]:checked'), site = !!b && b.value === 'Un site internet';
      toutes.forEach(function (f) { if (f.dataset.pour) f.disabled = (f.dataset.pour === 'site') !== site; });
      etapes = toutes.filter(function (f) { return !f.disabled; });
    }
    function aller(k, sansBouger) {
      suivreBesoin();
      if (k < 0 || k >= etapes.length || k === courante) return;
      etapes[courante].hidden = true;
      courante = k;
      etapes[k].hidden = false;
      barre.style.width = Math.round((k + 1) / etapes.length * 100) + '%';
      var c = etapes[k].querySelector('input:checked') || etapes[k].querySelector('input:not([type=hidden])');
      if (sansBouger) return;
      if (c) c.focus({ preventScroll: true });
      centrer(etapes[k]);
    }
    form.querySelectorAll('.choix label').forEach(function (l) {
      // Un clic ou un tap suffit : on passe à la question suivante tout de suite.
      // Au clavier (flèches, espace), on choisit puis on valide avec Entrée.
      l.addEventListener('click', function (ev) {
        // Le clic sur l'étiquette déclenche aussi un clic sur le bouton radio : on ne compte que le premier.
        if (ev.target.tagName === 'INPUT' || ev.detail === 0) return;
        setTimeout(function () { aller(courante + 1); }, 180);
      });
      l.querySelector('input').addEventListener('keydown', function (ev) {
        if (ev.key === 'Enter') { ev.preventDefault(); this.checked = true; aller(courante + 1); }
      });
    });
    form.querySelectorAll('.retour-etape').forEach(function (b) { b.addEventListener('click', function () { aller(courante - 1); }); });

    // Arrivée depuis une prestation : la première réponse est déjà connue, on passe à la suivante.
    var connu = { photo: 'Des photos', video: 'Des vidéos', site: 'Un site internet', graphisme: 'Un logo, une affiche ou un flyer' }[new URLSearchParams(location.search).get('besoin')];
    if (connu) $$('[name=besoin]', form).forEach(function (r) { if (r.value === connu) { r.checked = true; aller(1, true); } });

    function verifier() {
      var v = champ.value.trim(), chiffres = v.replace(/[\s.\-]/g, '');
      var email = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v);
      var tel = /^(0[1-9]\d{8}|\+33[1-9]\d{8})$/.test(chiffres);
      var msg = '';
      if (!v) msg = 'Indiquez un numéro de téléphone ou une adresse e-mail.';
      else if (v.indexOf('@') !== -1 && !email) msg = 'Cette adresse e-mail semble incomplète. Exemple : prenom@exemple.fr';
      else if (v.indexOf('@') === -1 && !tel) msg = 'Ce numéro ne semble pas valide. Exemple : 07 54 54 38 12 ou +33 7 54 54 38 12';
      champ.setAttribute('aria-invalid', msg ? 'true' : 'false');
      erreurContact.textContent = msg; erreurContact.hidden = !msg;
      return !msg;
    }
    // Pas de vérification à la sortie du champ : le message ferait bouger le bouton sous le doigt.
    // On vérifie à l'envoi, puis en direct pendant la correction.
    champ.addEventListener('input', function () { if (champ.getAttribute('aria-invalid') === 'true') verifier(); });

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (!verifier()) { champ.focus(); return; }
      var bouton = form.querySelector('button[type=submit]');
      bouton.disabled = true; bouton.classList.add('envoi'); bouton.textContent = 'Envoi en cours…'; erreurEnvoi.hidden = true;
      var donnees = Object.fromEntries(new FormData(form));
      donnees.subject = 'Demande de devis : ' + (donnees.besoin || '') + (donnees.prenom ? ' (' + donnees.prenom + ')' : '');
      donnees.from_name = 'Site Pech\'tacom';
      if (donnees.contact.indexOf('@') !== -1) donnees.replyto = donnees.contact;
      try { var u = JSON.parse(sessionStorage.getItem('pt-utm') || 'null'); if (u) Object.keys(u).forEach(function (k) { donnees[k] = u[k]; }); } catch (e) {}
      fetch('https://api.web3forms.com/submit', {
        method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(donnees)
      }).then(function (r) { return r.json(); }).then(function (r) {
        if (!r.success) throw new Error(r.message || 'Erreur');
        var recap = document.getElementById('recap');
        recap.innerHTML = Object.keys(LIBELLES).filter(function (k) { return donnees[k]; }).map(function (k) {
          return '<div><dt>' + LIBELLES[k] + '</dt><dd>' + echapper(String(donnees[k])) + '</dd></div>';
        }).join('');
        form.hidden = true; document.querySelector('.progression').hidden = true;
        var merci = document.getElementById('merci'); merci.hidden = false; merci.focus({ preventScroll: true }); centrer(merci);
      }).catch(function () {
        bouton.disabled = false; bouton.classList.remove('envoi'); bouton.textContent = 'Recevoir mon devis';
        erreurEnvoi.innerHTML = 'L\'envoi n\'a pas marché. Vérifiez votre connexion et réessayez, ou écrivez-nous à <a href="mailto:contact@pechtacom.fr">contact@pechtacom.fr</a>.';
        erreurEnvoi.hidden = false;
      });
    });
    var imprimer = document.querySelector('[data-imprimer]');
    if (imprimer) imprimer.addEventListener('click', function () { print(); });
  }
});
