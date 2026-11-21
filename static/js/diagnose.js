// Crop Doctor: diagnosis wizard
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var panels = Array.prototype.slice.call(document.querySelectorAll(".panel"));
  var steps = Array.prototype.slice.call(document.querySelectorAll("#wizSteps li"));
  var backBtn = $("backBtn"), nextBtn = $("nextBtn"), errBox = $("formError");
  var results = $("results"), wizard = $("wizard");
  var step = 1, TOTAL = 5;

  var SEV = { high: "High", medium: "Medium", low: "Low" };
  var URG = { high: "Act now", medium: "Inspect soon", low: "Keep watching" };

  function one(name) { var el = document.querySelector('input[name="' + name + '"]:checked'); return el; }
  function val(name) { var el = one(name); return el ? el.value : ""; }
  function lab(name) { var el = one(name); return el ? el.dataset.label : ""; }
  function symptoms() { return Array.prototype.map.call(document.querySelectorAll('input[name="symptom"]:checked'), function (e) { return e.value; }); }
  function symLabels() { return Array.prototype.map.call(document.querySelectorAll('input[name="symptom"]:checked'), function (e) { return e.dataset.label; }); }
  function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }
  function list(items) { return "<ul class=\"bullets\">" + items.map(function (i) { return "<li>" + esc(i) + "</li>"; }).join("") + "</ul>"; }

  function showError(m) { errBox.textContent = m || ""; errBox.hidden = !m; }

  function updateSummary() {
    var rows = [];
    if (lab("crop")) rows.push(["Crop", lab("crop")]);
    if (lab("stage")) rows.push(["Stage", lab("stage")]);
    var s = symLabels();
    if (s.length) rows.push(["Symptoms", s.join(", ")]);
    if (lab("weather")) rows.push(["Weather", lab("weather")]);
    if (step >= 4) { rows.push(["Recent rain", lab("rain")]); }
    if (lab("spreading")) rows.push(["Spread", lab("spreading")]);
    $("summaryList").innerHTML = rows.length
      ? rows.map(function (r) { return "<dt>" + esc(r[0]) + "</dt><dd>" + esc(r[1]) + "</dd>"; }).join("")
      : "<dt>Nothing yet</dt><dd>Start with your crop.</dd>";
  }

  function validate() {
    if (step === 1 && !val("crop")) return "Choose a crop to continue.";
    if (step === 2 && !val("stage")) return "Choose the growth stage to continue.";
    if (step === 3 && symptoms().length === 0) return "Select at least one symptom to continue.";
    if (step === 4) {
      if (!val("weather")) return "Choose the recent weather.";
      if (!val("spreading")) return "Say how far it has spread.";
    }
    return "";
  }

  function go(n) {
    step = n;
    panels.forEach(function (p) { p.hidden = Number(p.dataset.panel) !== step; });
    steps.forEach(function (li) {
      var s = Number(li.dataset.step);
      li.classList.toggle("active", s === step);
      li.classList.toggle("done", s < step);
    });
    backBtn.disabled = step === 1;
    nextBtn.textContent = step === TOTAL ? "Run diagnosis" : "Next";
    if (step === TOTAL) {
      $("reviewCard").innerHTML = "<dl>" + [
        ["Crop", lab("crop")], ["Growth stage", lab("stage")], ["Symptoms", symLabels().join(", ")],
        ["Weather", lab("weather")], ["Recent rain", lab("rain")], ["Spread", lab("spreading")]
      ].map(function (r) { return "<dt>" + esc(r[0]) + "</dt><dd>" + esc(r[1]) + "</dd>"; }).join("") + "</dl>";
    }
    showError("");
    updateSummary();
    wizard.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  nextBtn.addEventListener("click", function () {
    var err = validate();
    if (err) return showError(err);
    if (step < TOTAL) go(step + 1); else run();
  });
  backBtn.addEventListener("click", function () { if (step > 1) go(step - 1); });
  document.addEventListener("change", function (e) {
    if (e.target.matches("input")) { showError(""); updateSummary(); }
  });

  // Symptom part filter
  $("partFilter").addEventListener("click", function (e) {
    var b = e.target.closest(".chip"); if (!b) return;
    var part = b.dataset.part;
    Array.prototype.forEach.call($("partFilter").querySelectorAll(".chip"), function (x) { x.classList.toggle("active", x === b); });
    Array.prototype.forEach.call(document.querySelectorAll(".symptom"), function (s) {
      s.hidden = part !== "all" && s.dataset.part !== part;
    });
  });

  function run() {
    nextBtn.disabled = true; nextBtn.textContent = "Analyzing...";
    fetch("/api/diagnose", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ crop: val("crop"), stage: val("stage"), symptoms: symptoms(), weather: val("weather"),
                             rain: val("rain") === "yes", spreading: val("spreading") })
    }).then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (res) {
        if (!res.ok) throw new Error(res.d.error || "Something went wrong.");
        render(res.d);
      })
      .catch(function (e) { showError(e.message || "Could not reach the server."); })
      .then(function () { nextBtn.disabled = false; nextBtn.textContent = "Run diagnosis"; });
  }

  function reportText(d) {
    var L = ["CROP DOCTOR REPORT", "==================", "Crop: " + d.crop, "Stage: " + d.stage, "Symptoms: " + d.symptoms.join(", "),
             "Weather: " + d.weather, "Recent rain: " + (d.rain ? "Yes" : "No"), "Spread: " + d.spreading, "Urgency: " + d.urgency.toUpperCase(), ""];
    d.matches.forEach(function (m, i) { L.push((i + 1) + ". " + m.name + " (" + m.kind + ", match " + m.percent + "%)"); });
    if (d.plan) {
      L.push("", "TODAY"); d.plan.today.forEach(function (x) { L.push("- " + x); });
      L.push("", "THIS WEEK"); d.plan.week.forEach(function (x) { L.push("- " + x); });
      L.push("", "NEXT SEASON"); d.plan.season.forEach(function (x) { L.push("- " + x); });
    }
    L.push("", "General guidance only. Confirm with a local agriculture officer before spraying.");
    return L.join("\n");
  }

  function render(d) {
    var h = "";
    var top = d.matches[0];

    // A. Summary
    h += "<div class=\"res-head\"><div><p class=\"eyebrow dark\">Your report</p>";
    if (top) {
      h += "<h2>Most likely: " + esc(top.name) + "</h2>";
      h += "<p>" + esc(d.urgency_text) + " Confidence in the ranking is <strong>" + esc(d.confidence) + "</strong>.</p>";
    } else {
      h += "<h2>No strong match found</h2><p>" + esc(d.urgency_text) + "</p>";
    }
    h += "</div><span class=\"urgency u-" + d.urgency + "\">" + URG[d.urgency] + "</span></div>";
    h += "<div class=\"res-meta\"><span>" + esc(d.crop) + "</span><span>" + esc(d.stage) + "</span><span>" + d.symptoms.length + " symptom" + (d.symptoms.length === 1 ? "" : "s") + "</span><span>" + esc(d.spreading) + "</span></div>";

    // B. Matches
    if (d.matches.length) {
      h += "<h3 class=\"res-title\">Ranked matches</h3><div class=\"match-list\">";
      d.matches.forEach(function (m, i) {
        h += "<article class=\"match" + (i === 0 ? " first" : "") + "\"><img src=\"" + m.image + "\" alt=\"Illustration of " + esc(m.name) + "\" width=\"400\" height=\"260\">" +
          "<div class=\"match-body\"><div class=\"tag-row\"><span class=\"rank\">#" + (i + 1) + "</span><span class=\"tag kind-" + m.kind.toLowerCase().replace(/ /g, "-") + "\">" + esc(m.kind) + "</span><span class=\"tag sev-" + m.severity + "\">" + SEV[m.severity] + " severity</span></div>" +
          "<h4>" + esc(m.name) + "</h4><p>" + esc(m.summary) + "</p>" +
          "<div class=\"meter\" role=\"img\" aria-label=\"Match score " + m.percent + " percent\"><i style=\"width:" + m.percent + "%\"></i></div><p class=\"muted\">Match score " + m.percent + "%</p>" +
          "<p><a class=\"link-arrow\" href=\"/library/" + m.id + "\">Read the full guide</a></p></div></article>";
      });
      h += "</div>";

      // C. Why
      h += "<h3 class=\"res-title\">Why these matches</h3><div class=\"why-grid\">";
      d.matches.slice(0, 3).forEach(function (m) {
        h += "<article class=\"why\"><h4>" + esc(m.name) + "</h4>" + list(m.reasons) + "</article>";
      });
      h += "</div>";
    }

    // D. Plan
    if (d.plan) {
      h += "<h3 class=\"res-title\">Action plan for " + esc(d.top.name) + "</h3><div class=\"plan-grid\">" +
        "<article class=\"plan p1\"><h4>Today</h4>" + list(d.plan.today) + "</article>" +
        "<article class=\"plan p2\"><h4>This week</h4>" + list(d.plan.week) + "</article>" +
        "<article class=\"plan p3\"><h4>Next season</h4>" + list(d.plan.season) + "</article></div>";
    }

    // E. Tell apart
    if (d.matches.length > 1) {
      h += "<h3 class=\"res-title\">How to tell the top matches apart</h3><div class=\"why-grid\">";
      d.matches.slice(0, 2).forEach(function (m) { h += "<article class=\"why\"><h4>" + esc(m.name) + "</h4><p>" + esc(m.tell_apart) + "</p></article>"; });
      h += "</div>";
    }

    // F. Help
    h += "<aside class=\"helpline\"><div><h3>" + (d.expert ? "Please get this checked in person" : "Want a second opinion?") + "</h3>" +
      "<p>Call the Kisan Call Centre before you spray or remove any crop.</p></div><a class=\"phone\" href=\"tel:18001801551\">1800-180-1551</a></aside>";

    h += "<div class=\"btn-row\"><button class=\"btn btn-green\" id=\"dlBtn\" type=\"button\">Download report</button>" +
      "<button class=\"btn btn-ghost\" id=\"prBtn\" type=\"button\">Print</button>" +
      "<a class=\"btn btn-ghost\" href=\"/history\">View my reports</a>" +
      "<button class=\"btn btn-ghost\" id=\"newBtn\" type=\"button\">New diagnosis</button></div>" +
      "<p class=\"disclaimer\">This tool gives general guidance from a rule-based system and cannot confirm a diagnosis. Confirm with a local agriculture officer or Krishi Vigyan Kendra before using any chemical.</p>";

    results.innerHTML = h;
    results.hidden = false;
    wizard.hidden = true;
    results.scrollIntoView({ behavior: "smooth", block: "start" });

    $("dlBtn").addEventListener("click", function () {
      var blob = new Blob([reportText(d)], { type: "text/plain" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob); a.download = "crop-doctor-report.txt"; a.click();
      URL.revokeObjectURL(a.href);
    });
    $("prBtn").addEventListener("click", function () { window.print(); });
    $("newBtn").addEventListener("click", function () {
      document.querySelectorAll("input[type=radio]:not([name=rain]), input[type=checkbox]").forEach(function (e) { e.checked = false; });
      results.hidden = true; results.innerHTML = ""; wizard.hidden = false; go(1);
    });
  }

  updateSummary();
})();
