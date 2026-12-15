// Exit Readiness slide-in. Shows once per visit after the visitor scrolls; stays away for 7 days once closed.
(function () {
  if (document.body.hasAttribute("data-nopop")) return;
  var KEY = "drft-er-closed", DAY = 864e5;
  try { var t = +localStorage.getItem(KEY); if (t && Date.now() - t < 7 * DAY) return; if (sessionStorage.getItem(KEY)) return; } catch (e) {}
  var box = document.createElement("aside");
  box.className = "erpop"; box.setAttribute("role", "dialog"); box.setAttribute("aria-label", "Exit Readiness program");
  box.innerHTML =
    '<button type="button" class="erpop-x" aria-label="Close">&times;</button>' +
    '<div class="eyebrow">Not Ready To Sell Yet?</div>' +
    '<div class="erpop-h">Exit Readiness</div>' +
    '<div class="erpop-p"><b>$500 per month</b>, for three months.</div>' +
    '<ul><li>Call, text, or email me anytime about what\'s going on in the business.</li>' +
    '<li>You send me your numbers each month.</li>' +
    '<li>At month end, we sit down and go through the results the way a buyer would.</li></ul>' +
    '<div class="erpop-a"><a class="btn" href="/exit-readiness/#program">See How It Works</a>' +
    '<a class="btn btn-ghost" href="https://calendly.com/chris-drftadvisory/drft-intro">Book A Call</a></div>';
  var shown = false;
  function close() { box.classList.remove("in"); try { localStorage.setItem(KEY, Date.now()); sessionStorage.setItem(KEY, "1"); } catch (e) {} setTimeout(function () { box.remove(); }, 300); document.removeEventListener("keydown", esc); }
  function esc(ev) { if (ev.key === "Escape") close(); }
  function show() {
    if (shown) return; shown = true; window.removeEventListener("scroll", onScroll);
    document.body.appendChild(box); requestAnimationFrame(function () { box.classList.add("in"); });
    box.querySelector(".erpop-x").addEventListener("click", close); document.addEventListener("keydown", esc);
    try { sessionStorage.setItem(KEY, "1"); } catch (e) {}
  }
  function onScroll() {
    var doc = document.documentElement, max = doc.scrollHeight - window.innerHeight;
    if (window.scrollY > Math.min(900, max * 0.35)) show();
  }
  window.addEventListener("scroll", onScroll, { passive: true });
})();
