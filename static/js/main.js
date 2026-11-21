// Mobile navigation toggle
(function () {
  var btn = document.getElementById("navToggle");
  var list = document.getElementById("navLinks");
  if (!btn || !list) return;
  btn.addEventListener("click", function () {
    var open = list.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  });
})();
