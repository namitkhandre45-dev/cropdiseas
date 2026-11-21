// Disease library: search and filters
(function () {
  var q = document.getElementById("q");
  var crop = document.getElementById("cropFilter");
  var sev = document.getElementById("sevFilter");
  var kindBox = document.getElementById("kindFilter");
  var cards = Array.prototype.slice.call(document.querySelectorAll("#dgrid .dcard"));
  var count = document.getElementById("resultCount");
  var empty = document.getElementById("emptyMsg");
  var kind = "";

  function apply() {
    var text = q.value.trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (c) {
      var crops = c.dataset.crops.split(" ");
      var ok =
        (!text || c.dataset.name.indexOf(text) !== -1) &&
        (!crop.value || crops.indexOf(crop.value) !== -1 || crops.indexOf("all") !== -1) &&
        (!sev.value || c.dataset.severity === sev.value) &&
        (!kind || c.dataset.kind === kind);
      c.hidden = !ok;
      if (ok) shown++;
    });
    count.textContent = "Showing " + shown + " of " + cards.length;
    empty.hidden = shown !== 0;
  }

  q.addEventListener("input", apply);
  crop.addEventListener("change", apply);
  sev.addEventListener("change", apply);
  kindBox.addEventListener("click", function (e) {
    var b = e.target.closest(".chip");
    if (!b) return;
    kind = b.dataset.kind;
    Array.prototype.forEach.call(kindBox.querySelectorAll(".chip"), function (x) { x.classList.toggle("active", x === b); });
    apply();
  });
  apply();
})();
