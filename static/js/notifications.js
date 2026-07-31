/* ═══════════════════════════════════════════════════════
   notifications.js  —  Reminders & push notifications
═══════════════════════════════════════════════════════ */

window.notificationModule = (function () {

  async function init() {
    await checkReminders();
    // Check every 5 minutes
    setInterval(checkReminders, 5 * 60 * 1000);
  }

  async function checkReminders() {
    try {
      const data = await window.APP.API.get("/api/notifications/reminders");
      const badge = document.getElementById("reminder-badge");
      if (data.count > 0) {
        badge.textContent = data.count;
        badge.style.display = "inline-block";
      } else {
        badge.style.display = "none";
      }
    } catch (e) {
      console.error("Reminder check error:", e);
    }
  }

  async function openReminderModal() {
    try {
      const data = await window.APP.API.get("/api/notifications/reminders");
      const list = document.getElementById("reminder-list");

      if (data.count === 0) {
        list.innerHTML = `<li class="no-data">No pending payments. All clear.</li>`;
      } else {
        list.innerHTML = data.reminders.map(r => `
          <li class="reminder-item ${r.type}-item">
            <div class="ri-name">${escHtml(r.name)}</div>
            <div class="ri-amount">Pending: ${window.APP.formatINR(r.pending)}</div>
          </li>`).join("");
      }

      window.APP.openModal("reminder-modal");
    } catch (e) {
      window.APP.showToast("Error loading reminders.", "error");
    }
  }

  // ── PWA Push (optional, needs VAPID setup) ────────────────
  async function requestPushPermission() {
    if (!("Notification" in window)) {
      window.APP.showToast("Notifications not supported in this browser.", "error");
      return;
    }
    const perm = await Notification.requestPermission();
    if (perm === "granted") {
      window.APP.showToast("Notifications enabled.", "success");
    } else {
      window.APP.showToast("Notification permission denied.", "error");
    }
  }

  function escHtml(s) {
    return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
  }

  return { init, openReminderModal, checkReminders, requestPushPermission };
})();
