/* Runs before styles to restore the chosen theme without a wrong-theme flash.
   Only local visual preferences are stored; no application records are changed. */
(() => {
  "use strict";
  const root = document.documentElement;
  const preferenceKey = "akses-tuntas.theme";
  let theme = "light";
  let transitionFrame = null;
  try { if (window.localStorage.getItem(preferenceKey) === "dark") theme = "dark"; } catch (_) { /* Default remains light when storage is unavailable. */ }
  function applyTheme(next, persist = false) {
    theme = next === "dark" ? "dark" : "light";
    const changesPalette = root.dataset.theme !== theme;
    if (changesPalette) root.classList.add("theme-changing");
    root.dataset.theme = theme;
    const browserColor = document.querySelector('meta[name="theme-color"]');
    const browserScheme = document.querySelector('meta[name="color-scheme"]');
    if (browserColor) browserColor.content = theme === "light" ? "#ffffff" : "#090909";
    if (browserScheme) browserScheme.content = theme;
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
      button.setAttribute("aria-checked", String(theme === "light"));
      button.setAttribute("title", theme === "light" ? "Gunakan mode gelap" : "Gunakan mode terang");
      button.querySelector("[data-theme-label]").textContent = theme === "light" ? "Terang" : "Gelap";
      button.querySelectorAll("[data-theme-icon]").forEach((icon) => { icon.toggleAttribute("hidden", icon.getAttribute("data-theme-icon") !== theme); });
    });
    if (persist) {
      try { window.localStorage.setItem(preferenceKey, theme); } catch (_) { /* Switching still works without saving. */ }
    }
    if (changesPalette) {
      // Commit text and surface colors together, never black-on-black mid-swap.
      root.getBoundingClientRect();
      if (transitionFrame !== null) window.cancelAnimationFrame(transitionFrame);
      transitionFrame = window.requestAnimationFrame(() => {
        root.classList.remove("theme-changing");
        transitionFrame = null;
      });
    }
  }
  applyTheme(theme);
  function bindControls() {
    document.querySelectorAll("[data-theme-toggle]").forEach((button) => {
      button.addEventListener("click", () => applyTheme(theme === "light" ? "dark" : "light", true));
      button.hidden = false;
    });
    applyTheme(theme);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bindControls, { once: true });
  else bindControls();
  window.addEventListener("storage", (event) => {
    if (event.key === preferenceKey) applyTheme(event.newValue);
  });
})();
