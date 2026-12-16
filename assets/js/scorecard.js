/* Exit Readiness Scorecard: steps, scoring and Netlify submission. */
(function () {
  var form = document.getElementById("scorecard");
  if (!form) return;
  var steps = [].slice.call(form.querySelectorAll("[data-step]"));
  var bar = form.querySelector(".sc-bar i");
  var err = form.querySelector(".sc-error");
  var result = document.getElementById("sc-result");
  var runStay = JSON.parse(form.getAttribute("data-run-stay"));
  var at = 0;

  // Carry ad tracking values from the page address into the submission.
  var q = new URLSearchParams(location.search);
  ["utm_source", "utm_campaign", "utm_content"].forEach(function (k) {
    if (q.get(k)) form.elements[k].value = q.get(k);
  });

  function show(i, quiet) {
    at = i;
    steps.forEach(function (s, n) { s.hidden = n !== i; });
    bar.style.width = Math.round(((i + 1) / steps.length) * 100) + "%";
    err.hidden = true;
    if (!quiet) form.scrollIntoView({ block: "start" });
  }

  function complete(step) {
    var ok = true, seen = {};
    [].forEach.call(step.querySelectorAll("input[required], select[required]"), function (el) {
      if (el.type === "radio") {
        if (seen[el.name]) return;
        seen[el.name] = 1;
        if (!form.querySelector('input[name="' + el.name + '"]:checked')) ok = false;
      } else if (!el.value.trim() || (el.type === "email" && !/^\S+@\S+\.\S+$/.test(el.value.trim()))) ok = false;
    });
    err.hidden = ok;
    return ok;
  }

  function index(name) {
    var all = [].slice.call(form.querySelectorAll('input[name="' + name + '"]'));
    for (var i = 0; i < all.length; i++) if (all[i].checked) return i;
    return -1;
  }

  function score() {
    var total = 0;
    [].forEach.call(form.querySelectorAll("input[data-p]:checked"), function (el) { total += Number(el.getAttribute("data-p")); });
    var run = index("run_without_owner"), stay = index("stay_after_sale");
    if (run >= 0 && stay >= 0) total += runStay[run][stay];
    return total;
  }

  function band(n) {
    var t = [].slice.call(document.querySelectorAll("template[data-band]"));
    for (var i = 0; i < t.length; i++) if (n >= Number(t[i].getAttribute("data-band"))) return { name: t[i].getAttribute("data-name"), msg: t[i].content.textContent };
  }

  form.addEventListener("click", function (ev) {
    if (ev.target.hasAttribute("data-next")) { if (complete(steps[at])) show(at + 1); }
    else if (ev.target.hasAttribute("data-back")) show(at - 1);
  });

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    if (!complete(steps[at])) return;
    var n = score(), b = band(n);
    // Same test as before: sales of $2mm or more, or EBITDA of $1mm or more.
    var qualified = index("annual_sales") >= 1 || [2, 3].indexOf(index("ebitda")) >= 0 ? 1 : 0;
    form.elements.score.value = n;
    form.elements.band.value = b.name;
    form.elements.qualified.value = qualified;
    var body = new URLSearchParams(new FormData(form)).toString();
    var done = function () {
      document.getElementById("sc-num").textContent = n;
      document.getElementById("sc-band").textContent = b.name;
      document.getElementById("sc-msg").textContent = b.msg;
      form.hidden = true;
      result.hidden = false;
      result.focus();
      result.scrollIntoView({ block: "start" });
    };
    fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: body }).then(done, done);
  });

  show(0, true);
})();
