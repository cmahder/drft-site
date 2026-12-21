/* Shared first step for the Exit Readiness forms: name, email, industry, website.
   Posts to Netlify, keeps the answers in this tab, then shows or opens the scorecard questions. */
(function () {
  var form = document.querySelector("form[data-start]");
  if (!form) return;
  var E = form.elements, err = form.querySelector(".err"), KEY = "drft_start";
  var q = new URLSearchParams(location.search);
  ["utm_source", "utm_campaign", "utm_content"].forEach(function (k) { if (q.get(k)) E[k].value = q.get(k); });

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    err.textContent = "";
    function bad(k, m) { err.textContent = m; E[k].focus(); }
    var need = ["name", "email", "industry", "website"];
    for (var i = 0; i < need.length; i++) if (!E[need[i]].value.trim()) return bad(need[i], "Please fill in every box.");
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(E.email.value.trim())) return bad("email", "Please enter a valid email address.");
    var d = { from: form.getAttribute("name") };
    need.concat(["utm_source", "utm_campaign", "utm_content"]).forEach(function (k) { d[k] = E[k].value.trim(); });
    var stored = false;
    if (!window.drftScorecard) try { sessionStorage.setItem(KEY, JSON.stringify(d)); stored = true; } catch (x) {}
    var b = form.querySelector("button");
    b.disabled = true; b.textContent = "Working...";
    function go() {
      var next = form.getAttribute("data-start");
      if (window.drftScorecard) { if (window.fbq) fbq("track", "Lead"); window.drftScorecard(d); }
      else if (stored) { if (window.fbq) fbq("track", "Lead"); location.href = next; }
      else location.href = "/thanks/"; // the thank-you page records the Lead itself
    }
    fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams(new FormData(form)).toString() }).then(go, go);
  });
})();
