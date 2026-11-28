/* Progressive enhancements only. All records and transitions are handled by Django. */
(() => {
  "use strict";

  // Navigation stays expanded without JavaScript; only small screens collapse.
  const navToggle = document.querySelector(".nav-toggle");
  const mainNav = document.getElementById("main-nav");
  const mobileNav = window.matchMedia("(max-width: 809px)");
  if (navToggle && mainNav) {
    navToggle.hidden = false;
    function setNavOpen(open, returnFocus = false) {
      navToggle.setAttribute("aria-expanded", String(open));
      navToggle.setAttribute("aria-label", open ? "Tutup navigasi utama" : "Buka navigasi utama");
      mainNav.hidden = mobileNav.matches && !open;
      if (returnFocus) navToggle.focus();
    }
    setNavOpen(false);
    navToggle.addEventListener("click", () => {
      setNavOpen(navToggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && mobileNav.matches && navToggle.getAttribute("aria-expanded") === "true") {
        setNavOpen(false, true);
      }
    });
    document.addEventListener("click", (event) => {
      if (mobileNav.matches && !mainNav.contains(event.target) && !navToggle.contains(event.target)) setNavOpen(false);
    });
    mobileNav.addEventListener("change", () => setNavOpen(false));
  }

  // Native disclosures remain open without JS and become accordions on mobile.
  document.querySelectorAll("[data-responsive-disclosure]").forEach((disclosure) => {
    const summary = disclosure.querySelector(":scope > summary");
    function syncDisclosure() {
      disclosure.open = !mobileNav.matches;
      if (summary) {
        summary.tabIndex = mobileNav.matches ? 0 : -1;
        if (summary.classList.contains("case-disclosure-summary")) summary.hidden = !mobileNav.matches;
      }
    }
    syncDisclosure();
    mobileNav.addEventListener("change", syncDisclosure);
    disclosure.addEventListener("toggle", () => {
      if (!mobileNav.matches) disclosure.open = true;
    });
  });

  document.querySelectorAll(".form-field").forEach((group) => {
    const input = group.querySelector("input:not([type='hidden']), select, textarea");
    if (!input) return;
    const describedBy = new Set((input.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean));
    group.querySelectorAll(".field-hint[id], .field-errors[id]").forEach((note) => describedBy.add(note.id));
    if (describedBy.size) input.setAttribute("aria-describedby", [...describedBy].join(" "));
    if (group.classList.contains("has-error")) input.setAttribute("aria-invalid", "true");
  });

  // Reveal only on request; never read, copy, or store the password value.
  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    const input = document.getElementById(button.getAttribute("aria-controls"));
    if (!input || input.type !== "password") return;
    function setPasswordVisible(visible) {
      input.type = visible ? "text" : "password";
      const label = visible ? "Sembunyikan kata sandi" : "Tampilkan kata sandi";
      button.setAttribute("aria-pressed", String(visible));
      button.setAttribute("aria-label", label);
      button.title = label;
      button.querySelectorAll("[data-password-icon]").forEach((icon) => {
        icon.toggleAttribute("hidden", icon.dataset.passwordIcon !== (visible ? "hide" : "show"));
      });
    }
    input.closest(".password-field").classList.add("password-enhanced");
    button.hidden = false;
    button.addEventListener("click", () => setPasswordVisible(input.type === "password"));
    window.addEventListener("pagehide", () => setPasswordVisible(false));
  });

  const errorSummary = document.querySelector("[data-error-summary]");
  if (errorSummary) errorSummary.focus();

  const plannedDialog = document.getElementById("planned-feature-dialog");
  const plannedData = document.getElementById("planned-feature-data");
  let plannedCatalog = null;
  let plannedTrigger = null;
  if (plannedData) {
    try {
      const parsed = JSON.parse(plannedData.textContent);
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) plannedCatalog = parsed;
    } catch (_) {
      // Keep the links' normal GET navigation if information cannot be loaded.
    }
  }
  if (plannedDialog && typeof plannedDialog.showModal === "function" && plannedCatalog) {
    document.querySelectorAll("a[data-planned-feature]").forEach((link) => {
      link.addEventListener("click", (event) => {
        if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const key = link.dataset.plannedFeature;
        if (!Object.prototype.hasOwnProperty.call(plannedCatalog, key)) return;
        const feature = plannedCatalog[key];
        if (!feature || !["title", "stage", "description", "current_limit"].every((field) => typeof feature[field] === "string")) return;

        document.getElementById("planned-dialog-title").textContent = feature.title;
        document.getElementById("planned-dialog-stage").textContent = feature.stage;
        document.getElementById("planned-dialog-description").textContent = feature.description;
        document.getElementById("planned-dialog-limit").textContent = feature.current_limit;
        document.getElementById("planned-dialog-detail").href = link.href;
        try {
          plannedDialog.showModal();
        } catch (_) {
          return;
        }
        plannedTrigger = link;
        event.preventDefault();
      });
    });
    plannedDialog.querySelectorAll("[data-close-planned]").forEach((button) => {
      button.addEventListener("click", () => plannedDialog.close());
    });
    // Native Escape handling closes the dialog; both close paths restore focus.
    plannedDialog.addEventListener("close", () => {
      if (plannedTrigger && plannedTrigger.isConnected) plannedTrigger.focus();
      plannedTrigger = null;
    });
  }

  document.querySelectorAll("[data-copy-target]").forEach((button) => {
    button.addEventListener("click", async () => {
      const code = document.getElementById(button.dataset.copyTarget);
      const feedback = document.querySelector("[data-copy-feedback]");
      const label = button.querySelector("[data-copy-label]");
      if (!code) return;
      try {
        if (!navigator.clipboard || !window.isSecureContext) throw new Error("clipboard-unavailable");
        await navigator.clipboard.writeText(code.textContent.trim());
        if (label) label.textContent = "Tersalin";
        if (feedback) feedback.textContent = "Kode berhasil disalin. Simpan di tempat yang dapat Anda temukan kembali.";
      } catch (_) {
        code.focus();
        const selection = window.getSelection();
        const range = document.createRange();
        range.selectNodeContents(code);
        if (selection) {
          selection.removeAllRanges();
          selection.addRange(range);
        }
        if (feedback) feedback.textContent = "Kode sudah dipilih. Gunakan perintah Salin pada perangkat Anda.";
      }
    });
  });

  // Keep credentials accessible in a collapsed disclosure if native dialogs or JS are unavailable.
  const credentialDialog = document.getElementById("demo-credential-dialog");
  const credentialTrigger = document.getElementById("demo-credential-trigger");
  const credentialFallback = document.getElementById("demo-credential-fallback");
  const credentialContent = document.getElementById("demo-credential-content");
  const credentialBody = document.getElementById("demo-credential-body");
  if (credentialDialog && credentialTrigger && credentialFallback && credentialContent && credentialBody && typeof credentialDialog.showModal === "function") {
    credentialBody.appendChild(credentialContent);
    credentialDialog.setAttribute("aria-describedby", "demo-credential-description");
    credentialFallback.hidden = true;
    credentialTrigger.hidden = false;
    credentialTrigger.addEventListener("click", () => {
      try {
        credentialDialog.showModal();
      } catch (_) {
        credentialFallback.appendChild(credentialContent);
        credentialFallback.hidden = false;
        credentialFallback.open = true;
        credentialTrigger.hidden = true;
        credentialFallback.querySelector("summary").focus();
      }
    });
    credentialDialog.querySelectorAll("[data-close-credentials]").forEach((button) => {
      button.addEventListener("click", () => credentialDialog.close());
    });
    credentialDialog.addEventListener("close", () => {
      if (!credentialTrigger.hidden) credentialTrigger.focus();
    });
  }

  const photoInput = document.getElementById("id_photo");
  const photoPanel = document.getElementById("photo-preview-panel");
  const photoPreview = document.getElementById("photo-preview");
  const photoFeedback = document.getElementById("photo-feedback");
  if (photoInput && photoPanel && photoPreview && photoFeedback) {
    const dropzone = photoInput.closest("[data-photo-dropzone]");
    const photoLabel = dropzone?.querySelector("[data-photo-label]");
    const photoFilename = dropzone?.querySelector("[data-photo-filename]");
    if (dropzone) {
      dropzone.classList.add("photo-upload-enhanced");
      if (typeof DataTransfer === "function") {
        dropzone.querySelector("[data-photo-drag-hint]").hidden = false;
        const isFileDrag = (event) => Array.from(event.dataTransfer?.types || []).includes("Files");
        dropzone.addEventListener("dragover", (event) => {
          if (!isFileDrag(event)) return;
          event.preventDefault();
          event.dataTransfer.dropEffect = "copy";
          dropzone.classList.add("is-dragover");
        });
        dropzone.addEventListener("dragleave", (event) => {
          if (!dropzone.contains(event.relatedTarget)) dropzone.classList.remove("is-dragover");
        });
        dropzone.addEventListener("drop", (event) => {
          dropzone.classList.remove("is-dragover");
          if (!isFileDrag(event)) return;
          event.preventDefault();
          const files = event.dataTransfer.files;
          if (files.length !== 1) {
            photoFeedback.textContent = "Pilih satu foto saja, atau lanjutkan tanpa foto.";
            return;
          }
          try {
            photoInput.files = files;
          } catch (_) {
            photoFeedback.textContent = "Klik kotak unggah untuk memilih foto dari perangkat Anda.";
            return;
          }
          photoInput.dispatchEvent(new Event("change", { bubbles: true }));
        });
      }
    }
    let previewUrl = null;
    function clearPreview() {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
      previewUrl = null;
      photoPreview.removeAttribute("src");
      photoPanel.hidden = true;
      if (photoLabel) photoLabel.textContent = "Pilih foto hambatan";
      if (photoFilename) { photoFilename.textContent = ""; photoFilename.hidden = true; }
    }
    photoInput.addEventListener("change", () => {
      clearPreview();
      photoInput.setCustomValidity("");
      const file = photoInput.files[0];
      photoFeedback.textContent = "";
      if (!file) return;
      if (file.size > 5 * 1024 * 1024) {
        photoInput.value = "";
        photoFeedback.textContent = "Foto melebihi 5 MB. Pilih foto lain atau lanjutkan tanpa foto.";
        return;
      }
      if (photoLabel) photoLabel.textContent = "Ganti foto hambatan";
      if (photoFilename) { photoFilename.textContent = file.name; photoFilename.hidden = false; }
      previewUrl = URL.createObjectURL(file);
      photoPreview.src = previewUrl;
      photoPanel.hidden = false;
      photoFeedback.textContent = "Foto dipilih. Anda dapat mengganti atau menghapusnya sebelum mengirim.";
    });
    document.getElementById("remove-photo").addEventListener("click", () => {
      photoInput.value = "";
      clearPreview();
      photoFeedback.textContent = "Foto dihapus dari formulir. Laporan tetap dapat dikirim.";
      photoInput.focus();
    });
  }

  const pendingButtons = new Map();
  document.querySelectorAll("form[data-submit-form]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (event.defaultPrevented || !form.checkValidity()) return;
      const button = form.querySelector("button[type='submit'][data-submit-label]");
      if (!button) return;
      pendingButtons.set(button, button.innerHTML);
      button.disabled = true;
      button.textContent = button.dataset.submitLabel;
      button.setAttribute("aria-busy", "true");
    });
  });
  window.addEventListener("pageshow", () => {
    pendingButtons.forEach((markup, button) => {
      button.disabled = false;
      button.innerHTML = markup;
      button.removeAttribute("aria-busy");
    });
    pendingButtons.clear();
  });
})();
