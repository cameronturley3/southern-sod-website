(function () {
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("main-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  document.querySelectorAll(".has-sub > button").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var li = btn.parentElement;
      var open = !li.classList.contains("open");
      li.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  var preview = /github\.io$/i.test(location.hostname);
  document.querySelectorAll("form[data-quote]").forEach(function (form) {
    var note = form.querySelector("[data-form-note]");
    if (preview && note) {
      note.hidden = false;
    }
    form.addEventListener("submit", function (ev) {
      if (!preview) return;
      ev.preventDefault();
      if (note) note.hidden = false;
      var phone = form.getAttribute("data-phone") || "";
      if (note) {
        note.textContent = "This GitHub Pages preview cannot store quote requests or photo uploads. Call " + phone + ". The production site uses Netlify Forms. No submission was sent.";
      }
    });
  });
})();
