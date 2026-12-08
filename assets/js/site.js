/* =========================================================
   VANTAGE SITE SETTINGS — edit these values, nothing else.
   Phone and WhatsApp use international format, digits only
   (e.g. "2348012345678"). Leave blank to hide those buttons.
   ========================================================= */
var VANTAGE = {
  email: "info@vantage.com",
  phone: "",      // e.g. "2348012345678"
  whatsapp: "",   // e.g. "2348012345678"
  address: ""     // e.g. "12 Example Street, Victoria Island, Lagos"
};

(function () {
  "use strict";

  /* ---- Contact details ---- */
  function fmtPhone(d) { return "+" + d.replace(/^(\d{3})(\d{3})(\d{3})(\d+)$/, "$1 $2 $3 $4"); }
  var waText = encodeURIComponent("Hello Vantage, I would like to request a confidential consultation.");

  document.querySelectorAll("[data-email]").forEach(function (el) {
    el.href = "mailto:" + VANTAGE.email;
    if (el.hasAttribute("data-fill")) el.textContent = VANTAGE.email;
  });
  document.querySelectorAll("[data-needs-phone]").forEach(function (el) {
    if (!VANTAGE.phone) { el.hidden = true; return; }
    var a = el.matches("a") ? el : el.querySelector("a");
    if (a) { a.href = "tel:+" + VANTAGE.phone; if (a.hasAttribute("data-fill")) a.textContent = fmtPhone(VANTAGE.phone); }
  });
  document.querySelectorAll("[data-needs-wa]").forEach(function (el) {
    if (!VANTAGE.whatsapp) { el.hidden = true; return; }
    var a = el.matches("a") ? el : el.querySelector("a");
    if (a) { a.href = "https://wa.me/" + VANTAGE.whatsapp + "?text=" + waText; if (a.hasAttribute("data-fill")) a.textContent = fmtPhone(VANTAGE.whatsapp); }
  });
  document.querySelectorAll("[data-needs-address]").forEach(function (el) {
    if (!VANTAGE.address) { el.hidden = true; return; }
    var t = el.querySelector("[data-fill]") || el; t.textContent = VANTAGE.address;
  });

  /* ---- Mobile menu ---- */
  var toggle = document.querySelector(".burger");
  var nav = document.getElementById("site-nav");
  function setMenu(open) {
    nav.classList.toggle("open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.setAttribute("aria-label", open ? "Close menu" : "Menu");
    document.body.classList.toggle("menu-open", open);
  }
  if (toggle && nav) {
    toggle.addEventListener("click", function () { setMenu(!nav.classList.contains("open")); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("open")) { setMenu(false); toggle.focus(); } });
    window.matchMedia("(min-width: 1181px)").addEventListener("change", function (m) { if (m.matches) setMenu(false); });
  }

  /* ---- Enquiry form ----
     The site is static, so the form composes a confidential email
     to VANTAGE.email in the visitor's own mail app. Nothing is stored
     on this website. */
  var form = document.getElementById("enquiry-form");
  if (form) {
    var status = form.querySelector(".form-status");
    var params = new URLSearchParams(location.search);
    var pre = params.get("type");
    if (pre && form.type) {
      Array.prototype.forEach.call(form.type.options, function (o) { if (o.value === pre) form.type.value = pre; });
    }
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var ok = true;
      form.querySelectorAll("[required]").forEach(function (f) {
        var wrap = f.closest(".field") || f.closest(".consent") || f.parentElement;
        var bad = f.type === "checkbox" ? !f.checked : !f.value.trim() || (f.type === "email" && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value));
        wrap.classList.toggle("invalid", bad);
        if (bad) ok = false;
      });
      if (!ok) {
        status.className = "form-status";
        status.textContent = "Please complete the marked fields and accept the privacy policy.";
        var first = form.querySelector(".invalid input, .invalid select, .invalid textarea"); if (first) first.focus();
        return;
      }
      var d = new FormData(form);
      var lines = [
        "Confidential enquiry via vantage website",
        "",
        "Full name: " + d.get("name"),
        "Email: " + d.get("email"),
        "Phone: " + (d.get("phone") || "—"),
        "Type of investigation: " + d.get("type"),
        "Preferred contact method: " + d.get("method"),
        "Preferred consultation time: " + (d.get("time") || "—"),
        "",
        "Brief description:",
        d.get("message"),
        "",
        "Consent to privacy policy: Yes"
      ];
      var subject = "Confidential enquiry — " + d.get("type");
      window.location.href = "mailto:" + VANTAGE.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));
      status.className = "form-status";
      status.textContent = "Your email app should now open with your enquiry ready to send. If it does not, please write to " + VANTAGE.email + ".";
    });
  }

  var y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();
})();
