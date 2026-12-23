/* Pech'tacom — nouvelle version : filtres, visionneuse, parcours de devis. */
(function () {
  'use strict';

  /* ---------- Bouton fixe mobile : visible seulement si aucun autre bouton « Demander un devis » n'est à l'écran ---------- */
  var barreMobile = document.querySelector('.cta-mobile');
  if (barreMobile && 'IntersectionObserver' in window) {
    var visibles = new Set();
    var obs = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (en) { if (en.isIntersecting) visibles.add(en.target); else visibles.delete(en.target); });
      barreMobile.classList.toggle('visible', visibles.size === 0);
    });
    document.querySelectorAll('main .btn').forEach(function (b) { obs.observe(b); });
    if (!document.querySelector('main .btn')) barreMobile.classList.add('visible');
  } else if (barreMobile) { barreMobile.classList.add('visible'); }

  /* ---------- Filtres de la page Projets ---------- */
  var filtres = document.querySelectorAll('.filtre');
  if (filtres.length) {
    var vignettes = document.querySelectorAll('#liste-projets .vignette');
    var vide = document.querySelector('.vide');
    filtres.forEach(function (b) {
      b.addEventListener('click', function () {
        var f = b.dataset.filtre, n = 0;
        filtres.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        vignettes.forEach(function (v) {
          var ok = f === 'tout' || v.dataset.cats.split(' ').indexOf(f) !== -1;
          v.hidden = !ok; if (ok) n++;
        });
        if (vide) vide.hidden = n > 0;
      });
    });
  }

  /* ---------- Visionneuse des galeries ---------- */
  var dlg = document.getElementById('visionneuse');
  if (dlg && dlg.showModal) {
    var medias = Array.prototype.slice.call(document.querySelectorAll('.galerie .media'));
    var zone = dlg.querySelector('.v-media'), compteur = dlg.querySelector('.v-compteur'), i = 0, depart = null;
    function montrer(n) {
      i = (n + medias.length) % medias.length;
      var m = medias[i];
      zone.innerHTML = '';
      if (m.dataset.type === 'video') {
        var v = document.createElement('video');
        v.controls = true; v.autoplay = true; v.playsInline = true;
        v.innerHTML = '<source src="' + m.dataset.webm + '" type="video/webm"><source src="' + m.dataset.mp4 + '" type="video/mp4">';
        zone.appendChild(v);
      } else {
        var img = document.createElement('img');
        img.src = m.dataset.src; img.alt = m.querySelector('img').alt;
        zone.appendChild(img);
      }
      compteur.textContent = (i + 1) + ' / ' + medias.length;
    }
    medias.forEach(function (m, n) { m.addEventListener('click', function () { montrer(n); dlg.showModal(); }); });
    dlg.querySelector('.v-fermer').addEventListener('click', function () { dlg.close(); });
    dlg.querySelector('.v-prec').addEventListener('click', function () { montrer(i - 1); });
    dlg.querySelector('.v-suiv').addEventListener('click', function () { montrer(i + 1); });
    dlg.addEventListener('close', function () { zone.innerHTML = ''; medias[i].focus(); });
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
    var etapes = form.querySelectorAll('.etape'), barre = document.querySelector('.progression span');
    var champ = document.getElementById('contact'), erreurContact = document.getElementById('contact-erreur');
    var erreurEnvoi = document.getElementById('envoi-erreur'), courante = 0;

    function aller(n) {
      if (n < 0 || n >= etapes.length || n === courante) return;
      etapes[courante].hidden = true;
      courante = n;
      etapes[n].hidden = false;
      barre.style.width = Math.round((n + 1) / etapes.length * 100) + '%';
      var cible = etapes[n].querySelector('input:checked') || etapes[n].querySelector('input:not([type=hidden])');
      if (cible) cible.focus({ preventScroll: true });
      window.scrollTo({ top: 0 });
    }
    form.querySelectorAll('.choix label').forEach(function (l) {
      // Un clic ou un tap suffit : on passe à la question suivante tout de suite.
      // Au clavier (flèches, espace), on choisit puis on valide avec Entrée.
      l.addEventListener('click', function (ev) {
        // Le clic sur l'étiquette déclenche aussi un clic sur le bouton radio : on ne compte que le premier.
        if (ev.target.tagName === 'INPUT' || ev.detail === 0) return;
        setTimeout(function () { aller(courante + 1); }, 160);
      });
      l.querySelector('input').addEventListener('keydown', function (ev) {
        if (ev.key === 'Enter') { ev.preventDefault(); this.checked = true; aller(courante + 1); }
      });
    });
    form.querySelectorAll('.retour-etape').forEach(function (b) { b.addEventListener('click', function () { aller(courante - 1); }); });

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
      bouton.disabled = true; bouton.textContent = 'Envoi en cours…'; erreurEnvoi.hidden = true;
      var donnees = Object.fromEntries(new FormData(form));
      donnees.subject = 'Demande de devis : ' + (donnees.besoin || '') + (donnees.prenom ? ' (' + donnees.prenom + ')' : '');
      donnees.from_name = 'Site Pech\'tacom';
      if (donnees.contact.indexOf('@') !== -1) donnees.replyto = donnees.contact;
      fetch('https://api.web3forms.com/submit', {
        method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(donnees)
      }).then(function (r) { return r.json(); }).then(function (r) {
        if (!r.success) throw new Error(r.message || 'Erreur');
        form.hidden = true; document.querySelector('.progression').hidden = true;
        var merci = document.getElementById('merci'); merci.hidden = false; merci.focus();
      }).catch(function () {
        bouton.disabled = false; bouton.textContent = 'Recevoir mon devis';
        erreurEnvoi.innerHTML = 'L\'envoi n\'a pas marché. Vérifiez votre connexion et réessayez, ou écrivez-nous à <a href="mailto:contact@pechtacom.fr">contact@pechtacom.fr</a>.';
        erreurEnvoi.hidden = false;
      });
    });
  }
})();
