/* "Ask Chris a Question" form and the floating contact bar. Markup comes from contact.py.
   One form per page: it opens beside the button that was used and keeps anything already typed. */
(function () {
  var box = document.getElementById("ask"), header = document.querySelector(".site-header");
  if (!box || !header) return;
  var form = box.querySelector("form"), E = form.elements, err = box.querySelector(".ask-err");
  var EMAIL = "chris@drftadvisory.com", opener = null;
  var calm = window.matchMedia && matchMedia("(prefers-reduced-motion:reduce)").matches;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  // page path|placement, sent with questions and added to booking links, so each button can be compared
  function placeOf(el) { var p = el.closest("[data-pair]"); return p ? p.getAttribute("data-pair") : "page"; }

  // ---- phone menu
  var menuBtn = header.querySelector(".menu-btn");
  function menu(on) { header.classList.toggle("menu-open", on); menuBtn.setAttribute("aria-expanded", on ? "true" : "false"); }
  if (menuBtn) {
    menuBtn.addEventListener("click", function () { menu(!header.classList.contains("menu-open")); });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && header.classList.contains("menu-open")) { menu(false); menuBtn.focus(); } });
    document.addEventListener("click", function (ev) { if (!header.contains(ev.target)) menu(false); });
  }

  // ---- floating bar
  var navPair = header.querySelector("[data-pair]"), bar = document.createElement("div");
  bar.className = "askbar"; bar.setAttribute("data-pair", "floating-bar");
  bar.setAttribute("role", "region"); bar.setAttribute("aria-label", "Contact Chris");
  bar.innerHTML = navPair.innerHTML;
  document.body.appendChild(bar);
  document.body.classList.add("has-askbar");
  function seen(el) { var r = el.getBoundingClientRect(); return r.height > 0 && r.bottom > 0 && r.top < window.innerHeight; }
  function update() {
    var hide = seen(navPair) || box.contains(document.activeElement);
    // never double up on a pair already on screen, and never sit on top of a form
    each(document.querySelectorAll('[data-pair]:not(.askbar),form'), function (el) { if (!hide && el !== navPair && seen(el)) hide = true; });
    bar.classList.toggle("on", !hide);
  }
  var queued = false;
  function queue() { if (!queued) { queued = true; requestAnimationFrame(function () { queued = false; update(); }); } }
  window.addEventListener("scroll", queue, { passive: true });
  window.addEventListener("resize", queue);
  document.addEventListener("focusin", queue); document.addEventListener("focusout", queue);

  // ---- where the form opens
  function spotFor(btn) {
    var p = btn && btn.closest("[data-pair]"), where = p && p.getAttribute("data-pair");
    if (p && where !== "nav" && where !== "floating-bar") return p.closest(".callout") || p;
    var hero = document.querySelector('[data-pair="hero"]'), end = document.querySelector('[data-pair="post-end"]');
    // from the bar partway down a post, go to the end of the post rather than back to the top
    return hero || (where === "floating-bar" && end && end.closest(".callout")) || header;
  }
  function open(btn) {
    var spot = spotFor(btn);
    if (spot.nextElementSibling !== box) spot.parentNode.insertBefore(box, spot.nextSibling);
    box.classList.toggle("ask-page", spot === header);
    box.hidden = false; opener = btn;
    if (btn) E.placement.value = placeOf(btn); else E.placement.value = "link";
    (E.first_name.offsetParent ? E.first_name : box.querySelector(".ask-h")).focus({ preventScroll: true });
    var y = box.getBoundingClientRect().top + window.pageYOffset - 24;
    window.scrollTo({ top: Math.max(0, y), behavior: calm ? "auto" : "smooth" });
    if (window.fbq) fbq("trackCustom", "QuestionFormOpened", { page: location.pathname, placement: E.placement.value });
    queue();
  }
  function close() { box.hidden = true; if (opener && seen(opener)) opener.focus({ preventScroll: true }); queue(); }
  box.querySelector(".ask-x").addEventListener("click", close);
  box.addEventListener("keydown", function (ev) { if (ev.key === "Escape") close(); });

  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("[data-ask]");
    if (a) { ev.preventDefault(); open(a); return; }
    a = ev.target.closest && ev.target.closest("a[data-book]");
    if (!a) return;
    // Calendly shows these on each booking. Ad tags already on the link stay as they are.
    var u = new URL(a.href), q = u.searchParams;
    if (!q.get("utm_source")) q.set("utm_source", "drftadvisory.com");
    q.set("utm_medium", "website"); q.set("utm_term", location.pathname + "|" + placeOf(a));
    a.href = u.toString();
  }, true);

  // on an industry page, start with that industry chosen
  var h = document.querySelector('form[name="buyer-list"] select[name="industry"]');
  if (h && !E.industry.value) E.industry.value = h.value;

  // ---- sending
  form.noValidate = true;
  form.addEventListener("submit", function (ev) {
    ev.preventDefault(); err.textContent = "";
    function bad(k, m) { err.textContent = m; E[k].focus(); }
    var need = ["first_name", "email", "industry", "question"];
    for (var i = 0; i < need.length; i++) if (!E[need[i]].value.trim()) return bad(need[i], "Please fill in every box.");
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(E.email.value.trim())) return bad("email", "Please enter a valid email address.");
    var b = form.querySelector('button[type="submit"]'), label = b.textContent;
    b.disabled = true; b.textContent = "Sending...";
    fetch("/", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: new URLSearchParams(new FormData(form)).toString() })
      .then(function (r) { if (!r.ok) throw new Error(r.status); sent(); })
      .catch(function () { b.disabled = false; b.textContent = label; err.innerHTML = 'That did not go through. Please try again, or email <a href="mailto:' + EMAIL + '">' + EMAIL + "</a>."; });
  });
  function sent() {
    if (window.fbq) fbq("trackCustom", "QuestionSubmitted", { page: location.pathname, placement: E.placement.value });
    var done = document.createElement("div"); done.className = "ask-done"; done.tabIndex = -1; done.setAttribute("data-pair", "question-sent");
    var t = document.createElement("b"), p = document.createElement("p"), l = document.createElement("p");
    t.className = "ask-h"; t.textContent = "Thanks, " + E.first_name.value.trim() + ". Your question is in.";
    p.textContent = "Chris will reply personally to " + E.email.value.trim() + ".";
    l.innerHTML = 'Would you rather talk? <a href="' + navPair.querySelector("[data-book]").getAttribute("href") + '" data-book><b>Schedule a 15-minute call &rarr;</b></a>';
    done.appendChild(t); done.appendChild(p); done.appendChild(l);
    form.replaceWith(done); done.focus({ preventScroll: true });
    open = function () { box.hidden = false; box.scrollIntoView({ block: "center", behavior: calm ? "auto" : "smooth" }); };
    queue();
  }

  if (location.hash === "#ask") open(null);
  update();
})();
