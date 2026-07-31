/* ═══════════════════════════════════════════════════════
   dashboard.js  —  Summary cards
═══════════════════════════════════════════════════════ */

window.dashboardModule = (function () {

  async function init() {
    try {
      const data = await window.APP.API.get("/api/dashboard/summary");
      // Credit cards
      document.getElementById("credit-expected").textContent = window.APP.formatINR(data.credit.expected);
      document.getElementById("credit-received").textContent = window.APP.formatINR(data.credit.received);
      document.getElementById("credit-pending").textContent  = window.APP.formatINR(data.credit.pending);
      // Debit cards
      document.getElementById("debit-expected").textContent  = window.APP.formatINR(data.debit.expected);
      document.getElementById("debit-paid").textContent      = window.APP.formatINR(data.debit.paid);
      document.getElementById("debit-pending").textContent   = window.APP.formatINR(data.debit.pending);
    } catch (e) {
      console.error("Dashboard init error:", e);
    }
  }

  return { init };
})();
