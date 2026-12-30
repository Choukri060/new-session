/* MathSpace — carte « Développement du site » cachée (visible seulement pour vous).
   Ouvrir/fermer : 3 clics rapides sur le logo  OU  ?dev=VOTRE_CODE dans l'adresse.
   ATTENTION : c'est de la discrétion, pas de la sécurité (le code JS est lisible par tous).
   Cette carte ne contient qu'un lien vers 127.0.0.1 (votre propre appareil) : aucun secret, aucun jeton, aucune adresse réseau. */
(function () {
  'use strict';
  var LOGO = '[data-ms-logo]';                 // ajoutez cet attribut à votre logo : <img data-ms-logo ...>
  var DEV_HASH = '';                            // SHA-256 (hex) de votre code ; vide = option code désactivée. Voir README.
  var KEY = 'ms_dev_card', card = document.getElementById('ms-dev-card');
  if (!card) return;
  function show(on) { card.hidden = !on; try { on ? localStorage.setItem(KEY, '1') : localStorage.removeItem(KEY); } catch (e) {} }
  try { if (localStorage.getItem(KEY) === '1') show(true); } catch (e) {}
  // 3 clics (ou touchers) à moins de 700 ms d'intervalle
  var n = 0, t = 0;
  document.addEventListener('click', function (ev) {
    var logo = ev.target.closest && ev.target.closest(LOGO);
    if (!logo) return;
    var now = Date.now(); n = (now - t < 700) ? n + 1 : 1; t = now;
    if (n === 3) { n = 0; show(card.hidden); }
  });
  // ?dev=CODE  (comparé par empreinte ; le paramètre est retiré de l'adresse aussitôt)
  var m = /[?&]dev=([^&#]*)/.exec(location.search);
  if (m && DEV_HASH && window.crypto && crypto.subtle) {
    var code = decodeURIComponent(m[1]);
    crypto.subtle.digest('SHA-256', new TextEncoder().encode(code)).then(function (b) {
      var hex = Array.prototype.map.call(new Uint8Array(b), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
      if (hex === DEV_HASH) show(true);
      history.replaceState(null, '', location.pathname + location.hash);
    });
  } else if (m) { history.replaceState(null, '', location.pathname + location.hash); }
})();
