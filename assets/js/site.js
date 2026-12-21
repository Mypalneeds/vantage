/* =========================================================
   VANTAGE SITE SETTINGS
   The enquiry form opens the visitor's email app addressed to
   this inbox. Phone, text and WhatsApp links are written into
   the HTML itself (see build/gen.py to change them site-wide).
   ========================================================= */
var VANTAGE = {
  email: "info@usevantage.online"
};

(function () {
  "use strict";
  document.documentElement.classList.add("js");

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

  /* ---- Header shadow on scroll ---- */
  var hdr = document.querySelector(".site-header");
  function onScroll() { if (hdr) hdr.classList.toggle("scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  /* ---- Scroll reveal with stagger ---- */
  var groups = [".head", ".plate", ".cols > *", ".pull", ".after", ".index li", ".rows li", ".steps li", ".values li", ".pair > div", ".svc", ".split .ph", ".split .tx", ".faq details", ".close h2", ".close .lead", ".close .actions", ".details", ".form", ".fine", ".prose"];
  var targets = [];
  groups.forEach(function (sel) {
    document.querySelectorAll(sel).forEach(function (el) {
      if (el.closest(".hero")) return;
      var i = Array.prototype.indexOf.call(el.parentElement.children, el);
      el.classList.add("rv");
      if (/li$|> div$|> \*$|details$/.test(sel)) el.style.setProperty("--d", Math.min(i, 6) * 0.08 + "s");
      targets.push(el);
    });
  });
  if ("IntersectionObserver" in window) {
    var revealer = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); revealer.unobserve(e.target); } });
    }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
    targets.forEach(function (el) { revealer.observe(el); });
  } else { targets.forEach(function (el) { el.classList.add("in"); }); }

  /* ---- Gentle parallax on full-width photos ---- */
  var plates = document.querySelectorAll(".plate img, .hero-img");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce && plates.length) {
    var ticking = false;
    window.addEventListener("scroll", function () {
      if (ticking) return; ticking = true;
      requestAnimationFrame(function () {
        plates.forEach(function (img) {
          var r = img.parentElement.getBoundingClientRect();
          if (r.bottom < 0 || r.top > innerHeight) return;
          var off = (r.top + r.height / 2 - innerHeight / 2) * -0.06;
          img.style.transform = "translateY(" + off.toFixed(1) + "px) scale(1.08)";
        });
        ticking = false;
      });
    }, { passive: true });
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
