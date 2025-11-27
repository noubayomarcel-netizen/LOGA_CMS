/*
LOGA CMS - Lightweight App Helpers (static/js/app.js)
Provides utilities for selection, event binding, modals, and cross-page notifications.
*/

// Shorthand for element selection
function $(selector, scope = document) {
  return scope.querySelector(selector);
}
function $all(selector, scope = document) {
  return Array.from(scope.querySelectorAll(selector));
}

// Safe event binding
function on(el, event, handler) {
  if (el) el.addEventListener(event, handler);
}

// Modal helpers
function openModal(id) {
  const modal = $(`#${id}`);
  if (modal) {
    modal.style.display = "block";
    modal.classList.add("active");
  }
}
function closeModal(id) {
  const modal = $(`#${id}`);
  if (modal) {
    modal.style.display = "none";
    modal.classList.remove("active");
  }
}

// Cross-page notifications (basic localStorage implementation)
function notify(message, type = "info") {
  localStorage.setItem("LOGA_CMS_NOTIFICATION", JSON.stringify({ message, type }));
}

// Display notification if present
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

// Initialize on DOM ready
document.addEventListener("DOMContentLoaded", () => {
  console.log("LOGA CMS app.js ready");
  showNotification();

  // Example: wire up modal close buttons
  $all(".modal .close-btn").forEach(btn => {
    on(btn, "click", () => {
      const modal = btn.closest(".modal");
      if (modal) closeModal(modal.id);
    });
  });
});
