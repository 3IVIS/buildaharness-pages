// The site's language. An English page moves to its translation when the browser asks for that language; a choice made
// in the menu is remembered and always wins. A translated address opened directly is never moved. The apps on this
// site read the same remembered choice.
(function () {
  var NAMES = { en: 'English', de: 'Deutsch', es: 'Español', fr: 'Français', pt: 'Português', ru: 'Русский', zh: '简体中文', ja: '日本語', ar: 'العربية' };
  var TRANSLATED = ['/', '/apps', '/keys', '/safety', '/telemetry'];
  var KEY = 'buildaharness:language';
  var match = location.pathname.match(/^\/(de|es|fr|pt|ru|zh|ja|ar)(\/.*)$/);
  var current = match ? match[1] : 'en';
  var page = match ? match[2] : location.pathname;
  if (page === '/index.html') page = '/';
  page = page.replace(/\.html$/, '');
  if (TRANSLATED.indexOf(page) < 0) return;

  var chosen = null;
  try { chosen = localStorage.getItem(KEY); } catch (e) { /* storage is blocked: follow the browser */ }
  var preferred = navigator.languages || [navigator.language || 'en'];
  var wanted = NAMES[chosen] ? chosen : null;
  for (var i = 0; !wanted && i < preferred.length; i++) {
    var parts = String(preferred[i]).toLowerCase().split(/[-_]/);
    var code = parts[0];
    if (code === 'zh' && (parts.indexOf('hant') > 0 || (parts.indexOf('hans') < 0 && /^(tw|hk|mo)$/.test(parts[1] || '')))) continue;
    if (NAMES[code]) wanted = code;
  }
  if (current === 'en' && wanted && wanted !== 'en') {
    location.replace('/' + wanted + page + location.search + location.hash);
    return;
  }

  document.addEventListener('DOMContentLoaded', function () {
    var menu = document.getElementById('fullNavMenu');
    if (!menu) return;
    Object.keys(NAMES).forEach(function (code) {
      if (code === current) return;
      var link = document.createElement('a');
      link.href = (code === 'en' ? '' : '/' + code) + page;
      link.lang = code;
      link.textContent = NAMES[code];
      link.addEventListener('click', function () {
        try { localStorage.setItem(KEY, code); } catch (e) { /* the address still says which language */ }
      });
      menu.insertBefore(link, menu.firstChild);
    });
  });
})();
