/*
LOGA CMS - UI Script (static/js/ui.js)
Handles theme toggles, layout switches, modals, and notifications.
*/

// ============================
// DOM Helpers
// ============================
function $(selector, scope = document) {
  return scope.querySelector(selector);
}
function $all(selector, scope = document) {
  return Array.from(scope.querySelectorAll(selector));
}
function on(el, event, handler) {
  if (el) el.addEventListener(event, handler);
}

// ============================
// Theme Toggle (Light/Dark)
// ============================
function toggleTheme() {
  document.body.classList.toggle("dark-mode");
  const mode = document.body.classList.contains("dark-mode") ? "Dark" : "Light";
  const label = $("#mode-label");
  if (label) label.textContent = `${mode} Mode`;

  // Persist preference
  localStorage.setItem("LOGA_CMS_THEME", mode.toLowerCase());
}

function loadThemePreference() {
  const saved = localStorage.getItem("LOGA_CMS_THEME");
  if (saved === "dark") {
    document.body.classList.add("dark-mode");
    const label = $("#mode-label");
    if (label) label.textContent = "Dark Mode";
  }
}

// ============================
// Layout Toggle (Horizontal/Vertical)
// ============================
function toggleLayout() {
  const layout = $("#scoreboardLayout");
  if (!layout) return;

  if (layout.classList.contains("horizontal-layout")) {
    layout.classList.remove("horizontal-layout");
    layout.classList.add("vertical-layout");
    const label = $("#layout-label");
    if (label) label.textContent = "Vertical Layout";
    localStorage.setItem("LOGA_CMS_LAYOUT", "vertical");
  } else {
    layout.classList.remove("vertical-layout");
    layout.classList.add("horizontal-layout");
    const label = $("#layout-label");
    if (label) label.textContent = "Horizontal Layout";
    localStorage.setItem("LOGA_CMS_LAYOUT", "horizontal");
  }
}

function loadLayoutPreference() {
  const saved = localStorage.getItem("LOGA_CMS_LAYOUT");
  const layout = $("#scoreboardLayout");
  if (!layout || !saved) return;

  if (saved === "vertical") {
    layout.classList.remove("horizontal-layout");
    layout.classList.add("vertical-layout");
    const label = $("#layout-label");
    if (label) label.textContent = "Vertical Layout";
  }
}

// ============================
// Modals
// ============================
function openModal(id) {
  const modal = $(`#${id}`);
  if (modal) modal.classList.add("active");
}
function closeModal(id) {
  const modal = $(`#${id}`);
  if (modal) modal.classList.remove("active");
}

// Wire close buttons
function wireModalClose() {
  $all(".modal .close-btn").forEach(btn => {
    on(btn, "click", () => {
      const modal = btn.closest(".modal");
      if (modal) closeModal(modal.id);
    });
  });
}

// ============================
// Notifications
// ============================
function notify(message, type = "info") {
  localStorage.setItem("LOGA_CMS_NOTIFICATION", JSON.stringify({ message, type }));
}

function showNotification() {
  const data = localStorage.getItem("LOGA_CMS_NOTIFICATION");
  if (!data) return;

  const { message, type } = JSON.parse(data);
  const container = $("#notificationContainer");
  if (container) {
    container.innerHTML = `<div class="notification ${type}">${message}</div>`;
    setTimeout(() => {
      container.innerHTML = "";
      localStorage.removeItem("LOGA_CMS_NOTIFICATION");
    }, 4000);
  }
}

// ============================
// Init
// ============================
document.addEventListener("DOMContentLoaded", () => {
  console.log("LOGA CMS ui.js ready");

  // Load persisted preferences
  loadThemePreference();
  loadLayoutPreference();

  // Show notifications if any
  showNotification();

  // Wire modal close buttons
  wireModalClose();

  // Wire theme toggle button
  const themeBtn = $("#toggleThemeBtn");
  on(themeBtn, "click", toggleTheme);

  // Wire layout toggle button
  const layoutBtn = $("#toggleLayoutBtn");
  on(layoutBtn, "click", toggleLayout);
});
