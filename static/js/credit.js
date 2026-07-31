/* ═══════════════════════════════════════════════════════
   credit.js  —  Tenants & rent payments
═══════════════════════════════════════════════════════ */

window.creditModule = (function () {
  let allTenants = [];
  let currentFilter = "all";
  let searchQuery = "";
  // Payment modal state
  let pmTenantId = null;
  let pmMonthKey = null;
  let pmExpected = 0;
  let pmPayments = [];
  let editingPaymentId = null;

  // ── Load & render tenants ──────────────────────────────────
  async function init() {
    try {
      allTenants = await window.APP.API.get("/api/credit/tenants");
      await window.dashboardModule.init();
      renderTable();
    } catch (e) {
      console.error("Credit init error:", e);
    }
  }

  function renderTable() {
    const tbody = document.getElementById("credit-tbody");
    let tenants = allTenants;

    // Search
    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      tenants = tenants.filter(t =>
        t.house_number.toLowerCase().includes(q) ||
        t.tenant_name.toLowerCase().includes(q)
      );
    }

    // Filter
    if (currentFilter !== "all") {
      tenants = tenants.filter(t => {
        const current = t.months.find(m => m.type === "current");
        if (!current) return false;
        if (currentFilter === "pending")   return current.status === "red" || current.status === "orange";
        if (currentFilter === "completed") return current.status === "green";
        return true;
      });
    }

    if (tenants.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" class="no-data">No records found.</td></tr>`;
      return;
    }

    tbody.innerHTML = tenants.map(t => {
      const monthCells = t.months.map(m => `
        <td style="padding:0.4rem 0.6rem;">
          <div class="month-cell ${m.status}"
               onclick="window.creditModule.openPaymentModal('${t._id}','${m.key}',${t.expected_rent},'${m.label}')">
            ${window.APP.formatINR(m.received)}
          </div>
        </td>
      `).join("");

      return `
        <tr>
          <td class="td-mono td-name">${escHtml(t.house_number)}</td>
          <td>${escHtml(t.tenant_name)}</td>
          <td class="td-mono">${window.APP.formatINR(t.expected_rent)}</td>
          ${monthCells}
          <td>
            <div class="row-actions">
              <button class="btn-sm" onclick="window.creditModule.openEditTenant('${t._id}')">Edit</button>
              <button class="btn-sm danger" onclick="window.creditModule.deleteTenant('${t._id}','${escHtml(t.tenant_name)}')">Delete</button>
            </div>
          </td>
        </tr>`;
    }).join("");
  }

  // ── Add Tenant Modal ───────────────────────────────────────
  function openAddTenant() {
    document.getElementById("tenant-form").reset();
    document.getElementById("tenant-id").value = "";
    document.getElementById("tenant-modal-title").textContent = "Add Tenant";
    window.APP.openModal("tenant-modal");
  }

  function openEditTenant(id) {
    const t = allTenants.find(x => x._id === id);
    if (!t) return;
    document.getElementById("tenant-id").value       = t._id;
    document.getElementById("tenant-house").value    = t.house_number;
    document.getElementById("tenant-name").value     = t.tenant_name;
    document.getElementById("tenant-rent").value     = t.expected_rent;
    document.getElementById("tenant-due").value      = t.due_day;
    document.getElementById("tenant-modal-title").textContent = "Edit Tenant";
    window.APP.openModal("tenant-modal");
  }

  async function saveTenant() {
    const id    = document.getElementById("tenant-id").value;
    const house = document.getElementById("tenant-house").value.trim();
    const name  = document.getElementById("tenant-name").value.trim();
    const rent  = parseFloat(document.getElementById("tenant-rent").value) || 0;
    const due   = parseInt(document.getElementById("tenant-due").value) || 1;

    if (!house || !name || rent <= 0) {
      window.APP.showToast("Please fill all required fields.", "error");
      return;
    }

    try {
      if (id) {
        await window.APP.API.put(`/api/credit/tenants/${id}`, { house_number: house, tenant_name: name, expected_rent: rent, due_day: due });
        window.APP.showToast("Tenant updated.", "success");
      } else {
        await window.APP.API.post("/api/credit/tenants", { house_number: house, tenant_name: name, expected_rent: rent, due_day: due });
        window.APP.showToast("Tenant added.", "success");
      }
      window.APP.closeModal("tenant-modal");
      await init();
    } catch (e) {
      window.APP.showToast("Error saving tenant.", "error");
    }
  }

  async function deleteTenant(id, name) {
    if (!confirm(`Delete tenant "${name}"? All payment records will also be deleted.`)) return;
    try {
      await window.APP.API.delete(`/api/credit/tenants/${id}`);
      window.APP.showToast("Tenant deleted.", "success");
      await init();
    } catch (e) {
      window.APP.showToast("Error deleting tenant.", "error");
    }
  }

  // ── Payment Modal ──────────────────────────────────────────
  async function openPaymentModal(tenantId, monthKey, expected, monthLabel) {
    pmTenantId = tenantId;
    pmMonthKey = monthKey;
    pmExpected = parseFloat(expected) || 0;
    editingPaymentId = null;

    const tenant = allTenants.find(t => t._id === tenantId);
    const title = tenant ? `${tenant.house_number} — ${tenant.tenant_name}` : "";

    document.getElementById("pm-title").textContent = `Payments: ${title}`;
    document.getElementById("pm-month-label").textContent = monthLabel;
    document.getElementById("pm-expected").textContent = window.APP.formatINR(pmExpected);
    document.getElementById("pm-pay-date").value = window.APP.todayISO();
    document.getElementById("pm-pay-amount").value = "";
    document.getElementById("pm-pay-note").value = "";
    document.getElementById("pm-save-btn").textContent = "Add Payment";
    editingPaymentId = null;

    await refreshPaymentList();
    window.APP.openModal("payment-modal");
  }

  async function refreshPaymentList() {
    pmPayments = await window.APP.API.get(`/api/credit/payments/${pmTenantId}/${pmMonthKey}`);
    renderPaymentList();
  }

  function renderPaymentList() {
    const ul = document.getElementById("pm-payment-list");
    const total = pmPayments.reduce((s, p) => s + parseFloat(p.amount || 0), 0);
    document.getElementById("pm-total").textContent = window.APP.formatINR(total);

    if (pmPayments.length === 0) {
      ul.innerHTML = `<li class="no-data" style="padding:0.75rem 0;">No payments recorded yet.</li>`;
      return;
    }

    ul.innerHTML = pmPayments.map(p => `
      <li class="payment-item">
        <span class="pi-date">${window.APP.formatDate(p.date)}</span>
        <span class="pi-amount">${window.APP.formatINR(p.amount)}</span>
        ${p.note ? `<span style="font-size:0.75rem;color:var(--text-muted);flex:1;">${escHtml(p.note)}</span>` : ""}
        <div class="pi-actions">
          <button class="btn-sm" onclick="window.creditModule.editPayment('${p._id}')">Edit</button>
          <button class="btn-sm danger" onclick="window.creditModule.deletePayment('${p._id}')">Del</button>
        </div>
      </li>`).join("");
  }

  function editPayment(paymentId) {
    const p = pmPayments.find(x => x._id === paymentId);
    if (!p) return;
    editingPaymentId = paymentId;
    document.getElementById("pm-pay-date").value   = p.date || "";
    document.getElementById("pm-pay-amount").value = p.amount || "";
    document.getElementById("pm-pay-note").value   = p.note || "";
    document.getElementById("pm-save-btn").textContent = "Update Payment";
    document.getElementById("pm-pay-amount").focus();
  }

  async function savePayment() {
    const amount = parseFloat(document.getElementById("pm-pay-amount").value) || 0;
    const date   = document.getElementById("pm-pay-date").value;
    const note   = document.getElementById("pm-pay-note").value.trim();

    if (amount <= 0) { window.APP.showToast("Enter a valid amount.", "error"); return; }
    if (!date)       { window.APP.showToast("Select a date.", "error"); return; }

    try {
      if (editingPaymentId) {
        await window.APP.API.put(`/api/credit/payments/${editingPaymentId}`, { amount, date, note });
        window.APP.showToast("Payment updated.", "success");
        editingPaymentId = null;
        document.getElementById("pm-save-btn").textContent = "Add Payment";
      } else {
        await window.APP.API.post("/api/credit/payments", { tenant_id: pmTenantId, month_key: pmMonthKey, amount, date, note });
        window.APP.showToast("Payment added.", "success");
      }
      document.getElementById("pm-pay-amount").value = "";
      document.getElementById("pm-pay-note").value = "";
      await refreshPaymentList();
      // Refresh table row
      allTenants = await window.APP.API.get("/api/credit/tenants");
      renderTable();
      await window.dashboardModule.init();
    } catch (e) {
      window.APP.showToast("Error saving payment.", "error");
    }
  }

  async function deletePayment(paymentId) {
    if (!confirm("Delete this payment?")) return;
    try {
      await window.APP.API.delete(`/api/credit/payments/${paymentId}`);
      window.APP.showToast("Payment deleted.", "success");
      await refreshPaymentList();
      allTenants = await window.APP.API.get("/api/credit/tenants");
      renderTable();
      await window.dashboardModule.init();
    } catch (e) {
      window.APP.showToast("Error deleting payment.", "error");
    }
  }

  // ── Search & Filter ────────────────────────────────────────
  function setFilter(filter) {
    currentFilter = filter;
    document.querySelectorAll("#credit-filter-group .filter-btn").forEach(b => {
      b.classList.toggle("active", b.dataset.filter === filter);
    });
    renderTable();
  }

  function onSearch(val) {
    searchQuery = val.trim();
    renderTable();
  }

  // ── Utility ───────────────────────────────────────────────
  function escHtml(s) {
    return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  }

  return {
    init,
    openAddTenant,
    openEditTenant,
    saveTenant,
    deleteTenant,
    openPaymentModal,
    savePayment,
    editPayment,
    deletePayment,
    setFilter,
    onSearch,
  };
})();
