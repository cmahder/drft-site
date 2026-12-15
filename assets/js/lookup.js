// Buyer lookup on the home page. Figures from the DRFT Deal Tracker, updated December 14, 2026.
(function () {
  var T = "https://deals.drftadvisory.com/";
  var data = [
    { name: "Fire & Life Safety", deals: 88, buyers: 16, states: 27, note: "Pye-Barker Fire & Safety made 33 of 88 deals.", url: T + "fire-life-safety/" },
    { name: "Specialty Distribution", deals: 80, buyers: 34, states: 25, note: "Ferguson made 11 of 80 deals.", url: T + "specialty-distribution/" },
    { name: "BP Distribution", deals: 47, buyers: 26, states: 24, note: "The Home Depot made 6 of 47 deals.", url: T + "building-products-distribution/" },
    { name: "Landscaping", deals: 46, buyers: 18, states: 17, note: "18 buyers across 17 states.", url: T + "commercial-landscaping/" },
    { name: "HVAC", deals: 45, buyers: 25, states: 27, note: "Rocket Group made 6 of 45 deals.", url: T + "hvac/" },
    { name: "Plumbing", deals: 39, buyers: 22, states: 18, note: "Team First Home Services made 5 of 39 deals.", url: T + "plumbing/" },
    { name: "Electrical", deals: 38, buyers: 28, states: 22, note: "Commonwealth Electrical Technologies made 4 of 38 deals.", url: T + "electrical/" },
    { name: "BP Manufacturing", deals: 32, buyers: 29, states: 18, note: "No buyer made more than 2; the field is wide open.", url: T + "building-products-manufacturing/" },
    { name: "Diesel & Fleet", deals: 26, buyers: 16, states: 15, note: "No buyer made more than 3; the field is wide open.", url: T + "diesel-fleet-repair/" },
    { name: "Equipment Rental", deals: 21, buyers: 17, states: 13, note: "No buyer made more than 2; the field is wide open.", url: T + "equipment-rental/" }
  ];
  var root = document.querySelector("[data-lookup]");
  if (!root) return;
  var pills = root.querySelector(".pills");
  var el = function (k) { return root.querySelector("[data-k='" + k + "']"); };
  function show(i) {
    var d = data[i];
    el("deals").textContent = d.deals;
    el("buyers").textContent = d.buyers;
    el("states").textContent = d.states;
    el("note").textContent = d.note;
    el("go").setAttribute("href", d.url);
    Array.prototype.forEach.call(pills.children, function (b, k) { b.setAttribute("aria-pressed", k === i ? "true" : "false"); });
  }
  data.forEach(function (d, i) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "pill"; b.textContent = d.name;
    b.addEventListener("click", function () { show(i); });
    pills.appendChild(b);
  });
  show(0);
})();
