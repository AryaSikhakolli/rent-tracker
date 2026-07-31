/* ═══════════════════════════════════════════════════════
   app.js  —  Core utilities and tab management
═══════════════════════════════════════════════════════ */

function handleAuthResponse(res) {
  if (res.status === 401) {
    window.location.href = "/login";
    // Return a promise that never resolves, since we're navigating away.
    return new Promise(() => {});
  }
  return res.json();
}

const API = {
  get:    (url)      => fetch(url, { credentials: "same-origin" }).then(handleAuthResponse),
  post:   (url, d)   => fetch(url, { method: "POST",   credentials: "same-origin", headers: {"Content-Type":"application/json"}, body: JSON.stringify(d) }).then(handleAuthResponse),
  put:    (url, d)   => fetch(url, { method: "PUT",    credentials: "same-origin", headers: {"Content-Type":"application/json"}, body: JSON.stringify(d) }).then(handleAuthResponse),
  delete: (url)      => fetch(url, { method: "DELETE", credentials: "same-origin" }).then(handleAuthResponse),
};

// ── Toast ─────────────────────────────────────────────────────
function showToast(msg, type = "info", duration = 2800) {
  const container = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transition = "opacity 0.3s";
    setTimeout(() => el.remove(), 300);
  }, duration);
}

// ── Modal helpers ─────────────────────────────────────────────
function openModal(id) {
  document.getElementById(id).classList.add("open");
}

function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}

// Close modal when clicking overlay background
document.querySelectorAll(".modal-overlay").forEach(overlay => {
  overlay.addEventListener("click", e => {
    if (e.target === overlay) overlay.classList.remove("open");
  });
});

// ── Tabs ──────────────────────────────────────────────────────
document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    const tab = btn.dataset.tab;
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".section-panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`panel-${tab}`).classList.add("active");

    if (tab === "credit") window.creditModule.init();
    if (tab === "debit")  window.debitModule.init();
  });
});

// ── Formatters ────────────────────────────────────────────────
function formatINR(val) {
  const n = parseFloat(val) || 0;
  return "Rs." + n.toLocaleString("en-IN", { minimumFractionDigits: 0, maximumFractionDigits: 0 });
}

function formatDate(str) {
  if (!str) return "";
  const d = new Date(str);
  if (isNaN(d)) return str;
  return d.toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
}

function todayISO() {
  return new Date().toISOString().split("T")[0];
}

// ── Expose globals ────────────────────────────────────────────
window.APP = { API, showToast, openModal, closeModal, formatINR, formatDate, todayISO };

// ── Init on load ──────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  window.dashboardModule.init();
  window.creditModule.init();
  window.notificationModule.init();
});
