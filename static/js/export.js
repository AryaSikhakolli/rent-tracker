/* ═══════════════════════════════════════════════════════
   export.js  —  Excel export triggers
═══════════════════════════════════════════════════════ */

window.exportModule = (function () {

  function downloadFile(url, filename) {
    window.APP.showToast("Preparing export...", "info");
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  }

  function exportCredit()   { downloadFile("/api/export/credit",   "credit_export.xlsx"); }
  function exportDebit()    { downloadFile("/api/export/debit",    "debit_export.xlsx"); }
  function exportComplete() { downloadFile("/api/export/complete", "complete_report.xlsx"); }

  return { exportCredit, exportDebit, exportComplete };
})();
