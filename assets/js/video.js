/* Click-to-play YouTube players and episode lists (see videos.py). */
(function () {
  function play(btn, id, title) {
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0";
    f.title = title || "Video";
    f.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture";
    f.allowFullscreen = true;
    btn.replaceWith(f);
    return f;
  }
  document.addEventListener("click", function (ev) {
    var yt = ev.target.closest(".yt");
    if (yt) { play(yt, yt.getAttribute("data-yt"), yt.getAttribute("data-title")); return; }
    var ep = ev.target.closest(".ep");
    if (!ep) return;
    var box = ep.closest(".vseries"), slot = box.querySelector(".vs-player");
    [].forEach.call(box.querySelectorAll(".ep"), function (b) { b.classList.toggle("on", b === ep); });
    slot.innerHTML = "";
    var holder = document.createElement("button"); slot.appendChild(holder);
    play(holder, ep.getAttribute("data-yt"), ep.getAttribute("data-title"));
    if (slot.getBoundingClientRect().top < 0) slot.scrollIntoView({ block: "start", behavior: "smooth" });
  });
})();
