/* ═══════════════════════════════════════════════════════
   debit.js  —  Expenses & payments
═══════════════════════════════════════════════════════ */

window.debitModule = (function () {
  let allExpenses = [];
  let currentFilter = "all";
  let searchQuery = "";
  let pmExpenseId = null;
  let pmMonthKey = null;
  let pmExpected = 0;
  let pmPayments = [];
  let editingPaymentId = null;

  // ── Load & render ──────────────────────────────────────────
  async function init() {
    try {
      allExpenses = await window.APP.API.get("/api/debit/expenses");
      await window.dashboardModule.init();
      renderTable();
    } catch (e) {
      console.error("Debit init error:", e);
    }
  }

  function renderTable() {
    const tbody = document.getElementById("debit-tbody");
    let expenses = allExpenses;

    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      expenses = expenses.filter(e => e.expense_name.toLowerCase().includes(q));
    }

    if (currentFilter !== "all") {
      expenses = expenses.filter(e => {
        const current = e.months.find(m => m.type === "current");
        if (!current) return false;
        if (currentFilter === "pending")   return current.status === "red" || current.status === "orange";
        if (currentFilter === "completed") return current.status === "green";
        return true;
      });
    }

    if (expenses.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" class="no-data">No records found.</td></tr>`;
      return;
    }

    tbody.innerHTML = expenses.map(e => {
      const monthCells = e.months.map(m => `
        <td style="padding:0.4rem 0.6rem;">
          <div class="month-cell ${m.status}"
               onclick="window.debitModule.openPaymentModal('${e._id}','${m.key}',${e.expected_amount},'${m.label}','${escHtml(e.expense_name)}')">
            ${window.APP.formatINR(m.received)}
          </div>
        </td>
      `).join("");

      return `
        <tr>
          <td class="td-name">${escHtml(e.expense_name)}</td>
          <td class="td-mono">${window.APP.formatINR(e.expected_amount)}</td>
          ${monthCells}
          <td>
            <div class="row-actions">
              <button class="btn-sm" onclick="window.debitModule.openEditExpense('${e._id}')">Edit</button>
              <button class="btn-sm danger" onclick="window.debitModule.deleteExpense('${e._id}','${escHtml(e.expense_name)}')">Delete</button>
            </div>
          </td>
        </tr>`;
    }).join("");
  }

  // ── Add / Edit Expense ─────────────────────────────────────
  function openAddExpense() {
    document.getElementById("expense-form").reset();
    document.getElementById("expense-id").value = "";
    document.getElementById("expense-modal-title").textContent = "Add Expense";
    window.APP.openModal("expense-modal");
  }

  function openEditExpense(id) {
    const e = allExpenses.find(x => x._id === id);
    if (!e) return;
    document.getElementById("expense-id").value     = e._id;
    document.getElementById("expense-name").value   = e.expense_name;
    document.getElementById("expense-amount").value = e.expected_amount;
    document.getElementById("expense-due").value    = e.due_day;
    document.getElementById("expense-modal-title").textContent = "Edit Expense";
    window.APP.openModal("expense-modal");
  }

  async function saveExpense() {
    const id     = document.getElementById("expense-id").value;
    const name   = document.getElementById("expense-name").value.trim();
    const amount = parseFloat(document.getElementById("expense-amount").value) || 0;
    const due    = parseInt(document.getElementById("expense-due").value) || 1;

    if (!name || amount <= 0) {
      window.APP.showToast("Please fill all required fields.", "error");
      return;
    }

    try {
      if (id) {
        await window.APP.API.put(`/api/debit/expenses/${id}`, { expense_name: name, expected_amount: amount, due_day: due });
        window.APP.showToast("Expense updated.", "success");
      } else {
        await window.APP.API.post("/api/debit/expenses", { expense_name: name, expected_amount: amount, due_day: due });
        window.APP.showToast("Expense added.", "success");
      }
      window.APP.closeModal("expense-modal");
      await init();
    } catch (e) {
      window.APP.showToast("Error saving expense.", "error");
    }
  }

  async function deleteExpense(id, name) {
    if (!confirm(`Delete expense "${name}"? All payment records will also be deleted.`)) return;
    try {
      await window.APP.API.delete(`/api/debit/expenses/${id}`);
      window.APP.showToast("Expense deleted.", "success");
      await init();
    } catch (e) {
      window.APP.showToast("Error deleting.", "error");
    }
  }

  // ── Payment Modal ──────────────────────────────────────────
  async function openPaymentModal(expenseId, monthKey, expected, monthLabel, expenseName) {
    pmExpenseId  = expenseId;
    pmMonthKey   = monthKey;
    pmExpected   = parseFloat(expected) || 0;
    editingPaymentId = null;

    document.getElementById("dpm-title").textContent = `Payments: ${expenseName}`;
    document.getElementById("dpm-month-label").textContent = monthLabel;
    document.getElementById("dpm-expected").textContent = window.APP.formatINR(pmExpected);
    document.getElementById("dpm-pay-date").value = window.APP.todayISO();
    document.getElementById("dpm-pay-amount").value = "";
    document.getElementById("dpm-pay-note").value = "";
    document.getElementById("dpm-save-btn").textContent = "Add Payment";

    await refreshPaymentList();
    window.APP.openModal("debit-payment-modal");
  }

  async function refreshPaymentList() {
    pmPayments = await window.APP.API.get(`/api/debit/expense-payments/${pmExpenseId}/${pmMonthKey}`);
    renderPaymentList();
  }

  function renderPaymentList() {
    const ul = document.getElementById("dpm-payment-list");
    const total = pmPayments.reduce((s, p) => s + parseFloat(p.amount || 0), 0);
    document.getElementById("dpm-total").textContent = window.APP.formatINR(total);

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
          <button class="btn-sm" onclick="window.debitModule.editPayment('${p._id}')">Edit</button>
          <button class="btn-sm danger" onclick="window.debitModule.deletePayment('${p._id}')">Del</button>
        </div>
      </li>`).join("");
  }

  function editPayment(paymentId) {
    const p = pmPayments.find(x => x._id === paymentId);
    if (!p) return;
    editingPaymentId = paymentId;
    document.getElementById("dpm-pay-date").value   = p.date || "";
    document.getElementById("dpm-pay-amount").value = p.amount || "";
    document.getElementById("dpm-pay-note").value   = p.note || "";
    document.getElementById("dpm-save-btn").textContent = "Update Payment";
    document.getElementById("dpm-pay-amount").focus();
  }

  async function savePayment() {
    const amount = parseFloat(document.getElementById("dpm-pay-amount").value) || 0;
    const date   = document.getElementById("dpm-pay-date").value;
    const note   = document.getElementById("dpm-pay-note").value.trim();

    if (amount <= 0) { window.APP.showToast("Enter a valid amount.", "error"); return; }
    if (!date)       { window.APP.showToast("Select a date.", "error"); return; }

    try {
      if (editingPaymentId) {
        await window.APP.API.put(`/api/debit/expense-payments/${editingPaymentId}`, { amount, date, note });
        window.APP.showToast("Payment updated.", "success");
        editingPaymentId = null;
        document.getElementById("dpm-save-btn").textContent = "Add Payment";
      } else {
        await window.APP.API.post("/api/debit/expense-payments", { expense_id: pmExpenseId, month_key: pmMonthKey, amount, date, note });
        window.APP.showToast("Payment added.", "success");
      }
      document.getElementById("dpm-pay-amount").value = "";
      document.getElementById("dpm-pay-note").value = "";
      await refreshPaymentList();
      allExpenses = await window.APP.API.get("/api/debit/expenses");
      renderTable();
      await window.dashboardModule.init();
    } catch (e) {
      window.APP.showToast("Error saving payment.", "error");
    }
  }

  async function deletePayment(paymentId) {
    if (!confirm("Delete this payment?")) return;
    try {
      await window.APP.API.delete(`/api/debit/expense-payments/${paymentId}`);
      window.APP.showToast("Payment deleted.", "success");
      await refreshPaymentList();
      allExpenses = await window.APP.API.get("/api/debit/expenses");
      renderTable();
      await window.dashboardModule.init();
    } catch (e) {
      window.APP.showToast("Error deleting payment.", "error");
    }
  }

  function setFilter(filter) {
    currentFilter = filter;
    document.querySelectorAll("#debit-filter-group .filter-btn").forEach(b => {
      b.classList.toggle("active", b.dataset.filter === filter);
    });
    renderTable();
  }

  function onSearch(val) {
    searchQuery = val.trim();
    renderTable();
  }

  function escHtml(s) {
    return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  }

  return {
    init,
    openAddExpense,
    openEditExpense,
    saveExpense,
    deleteExpense,
    openPaymentModal,
    savePayment,
    editPayment,
    deletePayment,
    setFilter,
    onSearch,
  };
})();
