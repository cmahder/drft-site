/* Keeps ad campaign tags (utm_*) for the rest of the visit, so every form and Calendly link
   still carries them after the visitor clicks through from the page the ad opened. */
(function () {
  var KEY = "drft_utm", KEYS = ["utm_source", "utm_campaign", "utm_content"], q = new URLSearchParams(location.search), d = {};
  if (KEYS.some(function (k) { return q.get(k); })) {
    KEYS.forEach(function (k) { d[k] = q.get(k) || ""; });
    try { sessionStorage.setItem(KEY, JSON.stringify(d)); } catch (x) {}
  } else {
    try { d = JSON.parse(sessionStorage.getItem(KEY)) || {}; } catch (x) {}
  }
  KEYS.forEach(function (k) {
    if (!d[k]) return;
    document.querySelectorAll('form input[type="hidden"][name="' + k + '"]').forEach(function (i) { if (!i.value) i.value = d[k]; });
    document.querySelectorAll('a[href^="https://calendly.com/"]').forEach(function (a) {
      var u = new URL(a.href);
      if (!u.searchParams.get(k)) { u.searchParams.set(k, d[k]); a.href = u.toString(); }
    });
  });
})();
