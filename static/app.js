// app.js - small javascript for the whole website (made by Najia)
// 1) dark / light theme button   2) sidebar button on mobile   3) show / hide password

(function () {
  var root = document.documentElement;

  // ---- theme: the choice is saved in a cookie called "theme" ----
  function setTheme(name) {
    root.setAttribute("data-bs-theme", name);
    document.cookie = "theme=" + name + "; path=/; max-age=" + 365 * 24 * 60 * 60 + "; SameSite=Lax";
    document.dispatchEvent(new CustomEvent("themechange", { detail: name }));
  }
  document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      setTheme(root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark");
    });
  });

  // ---- sidebar on small screens ----
  var sidebar = document.getElementById("sidebar");
  var backdrop = document.getElementById("sideBackdrop");
  var menuBtn = document.getElementById("menuBtn");
  if (sidebar && menuBtn) {
    menuBtn.addEventListener("click", function () { sidebar.classList.toggle("open"); });
    if (backdrop) backdrop.addEventListener("click", function () { sidebar.classList.remove("open"); });
  }

  // ---- show / hide password ----
  document.querySelectorAll(".pw-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = btn.parentElement.querySelector("input");
      var icon = btn.querySelector("i");
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      icon.className = show ? "bi bi-eye-slash" : "bi bi-eye";
    });
  });
})();
