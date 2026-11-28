/* Presentation only: role-aware sidebar. No workflow/form state is changed. */
(() => {
  "use strict";
  const sidebar = document.getElementById("workspace-sidebar");
  const toggle = document.querySelector(".workspace-menu-toggle");
  const close = document.querySelector("[data-workspace-close]");
  const backdrop = document.querySelector("[data-workspace-backdrop]");
  const collapseButton = document.querySelector("[data-workspace-collapse]");
  const railTooltip = document.getElementById("workspace-rail-tooltip");
  if (!sidebar || !toggle || !close || !backdrop) return;
  const mobile = window.matchMedia("(max-width: 1199px)");
  const background = [document.getElementById("main-content"), document.querySelector(".workspace-footer"), document.querySelector(".demo-banner")].filter(Boolean);
  let open = false;
  const preferenceKey = "akses-tuntas.sidebar-collapsed";
  let collapsed = false;
  try { collapsed = window.localStorage.getItem(preferenceKey) === "true"; } catch (_) { /* Storage is optional. */ }
  function hideRailTooltip() {
    if (railTooltip) railTooltip.hidden = true;
  }
  function showRailTooltip(element) {
    if (!railTooltip || mobile.matches || !collapsed || document.querySelector("dialog[open]")) return;
    const bounds = element.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return;
    railTooltip.textContent = element.dataset.workspaceLabel || "";
    railTooltip.hidden = false;
    const height = railTooltip.getBoundingClientRect().height;
    railTooltip.style.left = `${sidebar.getBoundingClientRect().right + 8}px`;
    railTooltip.style.top = `${Math.max(8, Math.min(window.innerHeight - height - 8, bounds.top + (bounds.height - height) / 2))}px`;
  }
  function applyCollapsed() {
    const isRail = !mobile.matches && collapsed;
    document.body.classList.toggle("workspace-collapsed", isRail);
    if (collapseButton) {
      const label = isRail ? "Perluas sidebar" : "Ringkaskan sidebar";
      collapseButton.setAttribute("aria-expanded", String(!isRail));
      collapseButton.setAttribute("aria-label", label);
      collapseButton.querySelector(".workspace-collapse-label").textContent = label;
    }
    hideRailTooltip();
  }
  sidebar.querySelectorAll("a[href], .logout-form button").forEach((element) => {
    let label = element.getAttribute("aria-label") || element.textContent.replace(/\s+/g, " ").trim();
    if (element.matches(".planned-link")) {
      label = `${element.querySelector("span").textContent.trim()} (Direncanakan)`;
      const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      icon.setAttribute("class", "icon workspace-rail-planned-icon");
      icon.setAttribute("viewBox", "0 0 24 24");
      icon.setAttribute("aria-hidden", "true");
      icon.setAttribute("focusable", "false");
      const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
      use.setAttribute("href", "#icon-clock");
      icon.append(use); element.prepend(icon);
    }
    element.dataset.workspaceLabel = label;
    element.setAttribute("aria-label", label);
    element.setAttribute("title", label);
    element.addEventListener("mouseenter", () => showRailTooltip(element));
    element.addEventListener("mouseleave", hideRailTooltip);
    element.addEventListener("focus", () => showRailTooltip(element));
    element.addEventListener("blur", hideRailTooltip);
  });
  if (collapseButton) {
    collapseButton.addEventListener("click", () => {
      if (mobile.matches) return;
      collapsed = !collapsed;
      try { window.localStorage.setItem(preferenceKey, String(collapsed)); } catch (_) { /* Keep working without persistence. */ }
      applyCollapsed();
    });
  }
  sidebar.addEventListener("scroll", hideRailTooltip, { passive: true });
  window.addEventListener("resize", hideRailTooltip, { passive: true });
  function setOpen(value, returnFocus = false) {
    open = mobile.matches && value;
    sidebar.hidden = mobile.matches && !open;
    backdrop.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Tutup menu kerja" : "Buka menu kerja");
    document.body.classList.toggle("workspace-menu-open", open);
    background.forEach((element) => { element.inert = open; });
    if (open) {
      sidebar.setAttribute("role", "dialog");
      sidebar.setAttribute("aria-modal", "true");
      close.focus();
    } else {
      sidebar.removeAttribute("role");
      sidebar.removeAttribute("aria-modal");
      if (returnFocus && mobile.matches) toggle.focus();
    }
  }
  toggle.addEventListener("click", () => setOpen(!open, open));
  close.addEventListener("click", () => setOpen(false, true));
  backdrop.addEventListener("click", () => setOpen(false, true));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") hideRailTooltip();
    // Let native feature dialogs manage their own Escape and focus scope.
    if (!open || document.querySelector("dialog[open]")) return;
    if (event.key === "Escape") {
      event.preventDefault();
      setOpen(false, true);
    } else if (event.key === "Tab") {
      const targets = [...sidebar.querySelectorAll("a[href],button:not([disabled]),[tabindex='0']")].filter((element) => !element.hidden && element.getClientRects().length);
      const first = targets[0];
      const last = targets[targets.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault(); last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault(); first.focus();
      }
    }
  });
  sidebar.addEventListener("click", (event) => {
    if (open && event.target.closest("a[href]") && !event.defaultPrevented) setOpen(false);
  });
  mobile.addEventListener("change", () => {
    const focusWasInSidebar = sidebar.contains(document.activeElement);
    setOpen(false, focusWasInSidebar);
    applyCollapsed();
    if (!mobile.matches && document.activeElement === close && collapseButton) collapseButton.focus();
  });
  document.documentElement.classList.add("workspace-enhanced");
  toggle.hidden = false;
  close.hidden = false;
  if (collapseButton) collapseButton.hidden = false;
  applyCollapsed();
  setOpen(false);
})();
