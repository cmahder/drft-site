/* Shared first step for the Exit Readiness forms: name, email, industry, website, sales, profit, timing.
   Posts to Netlify, keeps the answers in this tab, then shows or opens the scorecard questions. */
(function () {
  var form = document.querySelector("form[data-start]");
  if (!form) return;
  var E = form.elements, err = form.querySelector(".err"), KEY = "drft_start";
  var q = new URLSearchParams(location.search);
  ["utm_source", "utm_campaign", "utm_content"].forEach(function (k) { if (q.get(k)) E[k].value = q.get(k); });

  // "4.5", "$4.5mm", "450k" and "4,500,000" all work. Plain numbers under 10,000 are read as millions.
  function dollars(s) {
    var t = String(s).toLowerCase().replace(/[$,\s]/g, ""), neg = /^\(.*\)$/.test(t) || /^-/.test(t);
    t = t.replace(/[()\-]/g, "");
    var m = /^(\d*\.?\d+)(k|m{1,2})?$/.exec(t);
    if (!m) return NaN;
    var x = parseFloat(m[1]);
    x *= m[2] === "k" ? 1e3 : m[2] ? 1e6 : x < 10000 ? 1e6 : 1;
    return neg ? -x : x;
  }
  function band(x, steps) { for (var i = 0; i < steps.length; i++) if (x < steps[i][0]) return steps[i][1]; }

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    err.textContent = "";
    function bad(k, m) { err.textContent = m; E[k].focus(); }
    var need = ["name", "email", "industry", "website", "sales", "profit", "sale_timing"];
    for (var i = 0; i < need.length; i++) if (!E[need[i]].value.trim()) return bad(need[i], "Please fill in every box.");
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(E.email.value.trim())) return bad("email", "Please enter a valid email address.");
    var sales = dollars(E.sales.value), profit = dollars(E.profit.value);
    if (!(sales > 0)) return bad("sales", "Please enter sales as a number, for example 4.5.");
    if (isNaN(profit)) return bad("profit", "Please enter profit as a number, for example 0.8.");
    if (profit >= sales) return bad("profit", "Profit should be less than sales. Please check both numbers.");
    E.annual_sales.value = band(sales, [[2e6, "Under $2mm"], [5e6, "$2mm to $5mm"], [1e7, "$5mm to $10mm"], [2.5e7, "$10mm to $25mm"], [Infinity, "$25mm+"]]);
    E.ebitda.value = band(profit, [[5e5, "Under $500K"], [1e6, "$500K to $1mm"], [3e6, "$1mm to $3mm"], [Infinity, "$3mm+"]]);
    E.qualified.value = sales >= 2e6 || profit >= 1e6 ? 1 : 0;
    var d = { from: form.getAttribute("name") };
    need.concat(["annual_sales", "ebitda", "qualified", "utm_source", "utm_campaign", "utm_content"]).forEach(function (k) { d[k] = E[k].value.trim(); });
    var stored = false;
    try { sessionStorage.setItem(KEY, JSON.stringify(d)); stored = true; } catch (x) {}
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
