/* TOPWAY site script: mobile menu, language memory. Content does not depend on this file. */
(function () {
  var header = document.querySelector("header.main");
  var burger = document.querySelector(".burger");
  if (burger && header) {
    burger.addEventListener("click", function () {
      var open = header.classList.toggle("open");
      burger.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && header.classList.contains("open")) { header.classList.remove("open"); burger.setAttribute("aria-expanded", "false"); burger.focus(); }
    });
  }
  // remember the language the visitor chose (used by the root language page)
  document.querySelectorAll(".lang a").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("topway-lang", a.hreflang === "en" ? "en" : "zh"); } catch (e) {} });
  });
  try { localStorage.setItem("topway-lang", document.documentElement.lang === "en" ? "en" : "zh"); } catch (e) {}
})();
