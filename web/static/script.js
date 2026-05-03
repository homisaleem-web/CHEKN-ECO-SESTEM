let currentSection = "dashboard";
let currentBatchId = null;
let currentBatchLabel = "";

const state = {
    batches: [],
    warehouses: [],
    daily: []
};

const sectionMeta = {
    dashboard: {
        title: "لوحة المتابعة",
        subtitle: "ملخص سريع لأداء الدورات وحركة العنابر."
    },
    warehouses: {
        title: "العنابر",
        subtitle: "إدارة العنابر والسعات والمواقع من شاشة واحدة."
    },
    batches: {
        title: "الدورات",
        subtitle: "إضافة الدورات ومراجعة بياناتها والوصول إلى السجلات اليومية بسرعة."
    },
    daily: {
        title: "السجلات اليومية",
        subtitle: "متابعة النفوق والعلف والملاحظات اليومية للدورة المختارة."
    }
};

document.addEventListener("DOMContentLoaded", () => {
    setupTheme();
    setupNavigation();
    setupActions();
    setupForms();
    setupSearch();
    setTodayDefaults();
    refreshCurrentView();
});

function setupTheme() {
    const themeBtn = document.getElementById("theme-toggle");
    const savedTheme = localStorage.getItem("theme");
    if (savedTheme === "dark") {
        document.documentElement.setAttribute("data-theme", "dark");
        themeBtn.innerHTML = '<i class="fa-solid fa-sun"></i>';
    }

    themeBtn.addEventListener("click", () => {
        const isDark = document.documentElement.getAttribute("data-theme") === "dark";
        if (isDark) {
            document.documentElement.removeAttribute("data-theme");
            localStorage.setItem("theme", "light");
            themeBtn.innerHTML = '<i class="fa-solid fa-moon"></i>';
        } else {
            document.documentElement.setAttribute("data-theme", "dark");
            localStorage.setItem("theme", "dark");
            themeBtn.innerHTML = '<i class="fa-solid fa-sun"></i>';
        }
    });
}

function setupNavigation() {
    document.querySelectorAll(".nav-link").forEach((button) => {
        button.addEventListener("click", () => {
            showSection(button.dataset.section);
        });
    });
}

function setupActions() {
    document.getElementById("refresh-btn").addEventListener("click", refreshCurrentView);
    document.getElementById("back-to-batches").addEventListener("click", () => showSection("batches"));

    document.querySelectorAll("[data-open-form]").forEach((button) => {
        button.addEventListener("click", async () => {
            const targetSection = getSectionForForm(button.dataset.openForm);
            if (targetSection && currentSection !== targetSection) {
                showSection(targetSection);
            }
            if (button.dataset.openForm === "batch-form" && state.warehouses.length === 0) {
                await fetchWarehousesOnly();
                populateWarehouseOptions();
            }
            openForm(button.dataset.openForm);
        });
    });

    document.querySelectorAll("[data-close-form]").forEach((button) => {
        button.addEventListener("click", () => closeForm(button.dataset.closeForm));
    });
}

function setupForms() {
    document.getElementById("warehouse-form").addEventListener("submit", submitWarehouseForm);
    document.getElementById("batch-form").addEventListener("submit", submitBatchForm);
    document.getElementById("daily-form").addEventListener("submit", submitDailyForm);
}

function getSectionForForm(formId) {
    if (formId === "warehouse-form") return "warehouses";
    if (formId === "batch-form") return "batches";
    if (formId === "daily-form") return "daily";
    return "";
}

function setupSearch() {
    bindSearch("dashboard-search", renderDashboardRows);
    bindSearch("warehouses-search", renderWarehousesRows);
    bindSearch("batches-search", renderBatchesRows);
    bindSearch("daily-search", renderDailyRows);
}

function bindSearch(inputId, renderer) {
    const input = document.getElementById(inputId);
    input.addEventListener("input", renderer);
}

function setTodayDefaults() {
    const today = new Date().toISOString().split("T")[0];
    document.getElementById("batch-date-in").value = today;
    document.getElementById("daily-date").value = today;
}

function showSection(section) {
    currentSection = section;

    document.querySelectorAll(".page-section").forEach((el) => el.classList.remove("active"));
    document.getElementById(`sec-${section}`).classList.add("active");

    document.querySelectorAll(".nav-link").forEach((button) => {
        button.classList.toggle("active", button.dataset.section === section);
    });

    updatePageHeader(section);
    closeAllForms();
    refreshCurrentView();
}

function updatePageHeader(section) {
    const title = document.getElementById("page-title");
    const subtitle = document.getElementById("page-subtitle");
    const meta = sectionMeta[section];
    if (!meta) return;

    title.textContent = meta.title;
    subtitle.textContent = meta.subtitle;
}

function refreshCurrentView() {
    if (currentSection === "dashboard") {
        loadDashboard();
        return;
    }
    if (currentSection === "warehouses") {
        loadWarehouses();
        return;
    }
    if (currentSection === "batches") {
        loadBatches();
        return;
    }
    if (currentSection === "daily" && currentBatchId) {
        loadDaily(currentBatchId, currentBatchLabel);
    }
}

function openForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    form.classList.remove("hidden");
    const firstField = form.querySelector("input, select, textarea");
    if (firstField) firstField.focus();
}

function closeForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    form.classList.add("hidden");
    form.reset();
    setTodayDefaults();
    if (formId === "batch-form") populateWarehouseOptions();
}

function closeAllForms() {
    document.querySelectorAll(".inline-form").forEach((form) => form.classList.add("hidden"));
}

function showFeedback(message, type = "success") {
    const banner = document.getElementById("feedback-banner");
    banner.textContent = message;
    banner.className = `feedback-banner ${type}`;
    banner.hidden = false;

    window.clearTimeout(showFeedback.timer);
    showFeedback.timer = window.setTimeout(() => {
        banner.hidden = true;
    }, 3200);
}

function formatNumber(value) {
    return Number(value || 0).toLocaleString();
}

function escapeHtml(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function matchesQuery(recordText, query) {
    return recordText.toLowerCase().includes(query.toLowerCase());
}

function setEmptyState(id, show) {
    document.getElementById(id).hidden = !show;
}

async function loadDashboard() {
    try {
        const [dashboardRes, batchesRes] = await Promise.all([
            fetch("/api/dashboard"),
            fetch("/api/batches")
        ]);
        const dashboard = await dashboardRes.json();
        state.batches = await batchesRes.json();

        document.getElementById("kpi-batches").textContent = formatNumber(dashboard.total_batches);
        document.getElementById("kpi-profit").textContent = `${formatNumber(dashboard.total_profit)} ريال`;
        document.getElementById("kpi-profit").style.color = dashboard.total_profit < 0 ? "var(--danger)" : "";
        document.getElementById("kpi-chicks").textContent = formatNumber(dashboard.total_chicks);
        document.getElementById("kpi-mortality").textContent = `${dashboard.mortality}%`;

        renderDashboardRows();
    } catch (error) {
        showFeedback("تعذر تحميل لوحة المتابعة.", "error");
    }
}

function renderDashboardRows() {
    const tbody = document.getElementById("dash-batches");
    const query = document.getElementById("dashboard-search").value.trim();
    const rows = state.batches
        .filter((batch) => matchesQuery(`${batch.batch_num} ${batch.warehouse || ""} ${batch.date_in || ""}`, query))
        .slice(0, 8);

    tbody.innerHTML = rows.map((batch) => {
        const isLoss = Number(batch.net_result) < 0;
        const profitClass = isLoss ? "loss" : "win";
        const profitText = `${isLoss ? "خسارة" : "ربح"} ${formatNumber(Math.abs(batch.net_result))}`;
        const isActive = !batch.date_out || batch.date_out === "مستمرة";

        return `
            <tr>
                <td data-label="الدورة">#${escapeHtml(batch.batch_num)}</td>
                <td data-label="العنبر">${escapeHtml(batch.warehouse || "غير محدد")}</td>
                <td data-label="تاريخ الدخول">${escapeHtml(batch.date_in || "-")}</td>
                <td data-label="الطيور">${formatNumber(batch.chicks)}</td>
                <td data-label="النفوق">${formatNumber(batch.total_dead)}</td>
                <td data-label="النتيجة"><span class="badge ${profitClass}">${profitText}</span></td>
                <td data-label="الحالة"><span class="badge ${isActive ? "active" : "done"}">${isActive ? "نشطة" : "مكتملة"}</span></td>
            </tr>
        `;
    }).join("");

    setEmptyState("dashboard-empty", rows.length === 0);
}

async function loadWarehouses() {
    try {
        await fetchWarehousesOnly();
        populateWarehouseOptions();
        renderWarehousesRows();
    } catch (error) {
        showFeedback("تعذر تحميل بيانات العنابر.", "error");
    }
}

async function fetchWarehousesOnly() {
    const response = await fetch("/api/warehouses");
    state.warehouses = await response.json();
}

function populateWarehouseOptions() {
    const select = document.getElementById("batch-warehouse");
    if (!select) return;

    if (state.warehouses.length === 0) {
        select.innerHTML = '<option value="">أضف عنبرًا أولاً</option>';
        return;
    }

    select.innerHTML = state.warehouses.map((warehouse) => (
        `<option value="${warehouse.id}">${escapeHtml(warehouse.name)}</option>`
    )).join("");
}

function renderWarehousesRows() {
    const tbody = document.getElementById("wh-body");
    const query = document.getElementById("warehouses-search").value.trim();
    const rows = state.warehouses.filter((warehouse) =>
        matchesQuery(`${warehouse.name || ""} ${warehouse.location || ""} ${warehouse.capacity || ""}`, query)
    );

    tbody.innerHTML = rows.map((warehouse) => `
        <tr>
            <td data-label="م">${warehouse.id}</td>
            <td data-label="اسم العنبر">${escapeHtml(warehouse.name)}</td>
            <td data-label="السعة">${formatNumber(warehouse.capacity)}</td>
            <td data-label="الموقع">${escapeHtml(warehouse.location || "-")}</td>
        </tr>
    `).join("");

    setEmptyState("warehouses-empty", rows.length === 0);
}

async function submitWarehouseForm(event) {
    event.preventDefault();

    const payload = {
        name: document.getElementById("warehouse-name").value.trim(),
        capacity: Number(document.getElementById("warehouse-capacity").value),
        location: document.getElementById("warehouse-location").value.trim()
    };

    if (!payload.name || !payload.capacity) {
        showFeedback("يرجى إدخال اسم العنبر والسعة.", "error");
        return;
    }

    try {
        await fetch("/api/warehouses", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        closeForm("warehouse-form");
        await loadWarehouses();
        showFeedback("تمت إضافة العنبر بنجاح.");
    } catch (error) {
        showFeedback("تعذر حفظ العنبر.", "error");
    }
}

async function loadBatches() {
    try {
        const [batchesRes, warehousesRes] = await Promise.all([
            fetch("/api/batches"),
            fetch("/api/warehouses")
        ]);

        state.batches = await batchesRes.json();
        state.warehouses = await warehousesRes.json();
        populateWarehouseOptions();
        renderBatchesRows();
    } catch (error) {
        showFeedback("تعذر تحميل الدورات.", "error");
    }
}

function renderBatchesRows() {
    const tbody = document.getElementById("batches-body");
    const query = document.getElementById("batches-search").value.trim();
    const rows = state.batches.filter((batch) =>
        matchesQuery(`${batch.batch_num || ""} ${batch.date_in || ""} ${batch.warehouse || ""}`, query)
    );

    tbody.innerHTML = rows.map((batch) => `
        <tr>
            <td data-label="رقم الدورة">#${escapeHtml(batch.batch_num)}</td>
            <td data-label="العنبر">${escapeHtml(batch.warehouse || "غير محدد")}</td>
            <td data-label="تاريخ الدخول">${escapeHtml(batch.date_in || "-")}</td>
            <td data-label="عدد الكتاكيت">${formatNumber(batch.chicks)}</td>
            <td data-label="صافي النتيجة">
                <span class="badge ${Number(batch.net_result) < 0 ? "loss" : "win"}">${formatNumber(batch.net_result)} ريال</span>
            </td>
            <td data-label="السجلات اليومية">
                <button type="button" class="btn btn-soft view-daily-btn" data-id="${batch.id}" data-batch="${escapeHtml(batch.batch_num)}">
                    <i class="fa-solid fa-eye"></i>
                    <span>عرض السجلات</span>
                </button>
            </td>
        </tr>
    `).join("");

    tbody.querySelectorAll(".view-daily-btn").forEach((button) => {
        button.addEventListener("click", () => {
            viewDaily(Number(button.dataset.id), button.dataset.batch);
        });
    });

    setEmptyState("batches-empty", rows.length === 0);
}

async function submitBatchForm(event) {
    event.preventDefault();

    const payload = {
        batch_num: document.getElementById("batch-num").value.trim(),
        chicks: Number(document.getElementById("batch-chicks").value),
        warehouse_id: Number(document.getElementById("batch-warehouse").value),
        date_in: document.getElementById("batch-date-in").value
    };

    if (!payload.batch_num || !payload.chicks || !payload.warehouse_id || !payload.date_in) {
        showFeedback("يرجى تعبئة جميع حقول الدورة.", "error");
        return;
    }

    try {
        await fetch("/api/batches", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        closeForm("batch-form");
        await loadBatches();
        showFeedback("تمت إضافة الدورة بنجاح.");
    } catch (error) {
        showFeedback("تعذر حفظ الدورة.", "error");
    }
}

function viewDaily(id, batchNum) {
    currentBatchId = id;
    currentBatchLabel = batchNum;
    showSection("daily");
}

async function loadDaily(batchId, batchLabel) {
    try {
        const response = await fetch(`/api/batches/${batchId}/daily`);
        state.daily = await response.json();
        document.getElementById("did").textContent = `#${batchLabel}`;
        document.getElementById("daily-summary").textContent = `عرض السجلات اليومية للدورة #${batchLabel} مع إمكانية إضافة سجل جديد من نفس الصفحة.`;
        renderDailyRows();
    } catch (error) {
        showFeedback("تعذر تحميل السجلات اليومية.", "error");
    }
}

function renderDailyRows() {
    const tbody = document.getElementById("daily-body");
    const query = document.getElementById("daily-search").value.trim();
    const rows = state.daily.filter((daily) =>
        matchesQuery(`${daily.rec_date || ""} ${daily.notes || ""} ${daily.day_num || ""}`, query)
    );

    tbody.innerHTML = rows.map((daily) => `
        <tr>
            <td data-label="التاريخ">${escapeHtml(daily.rec_date || "-")}</td>
            <td data-label="اليوم">${formatNumber(daily.day_num)}</td>
            <td data-label="النفوق">${formatNumber(daily.dead_count)}</td>
            <td data-label="العلف">${formatNumber(daily.feed_kg)} كجم</td>
            <td data-label="ملاحظات">${escapeHtml(daily.notes || "-")}</td>
        </tr>
    `).join("");

    setEmptyState("daily-empty", rows.length === 0);
}

async function submitDailyForm(event) {
    event.preventDefault();

    if (!currentBatchId) {
        showFeedback("اختر دورة أولاً قبل إضافة سجل يومي.", "error");
        return;
    }

    const payload = {
        rec_date: document.getElementById("daily-date").value,
        day_num: Number(document.getElementById("daily-day").value),
        dead_count: Number(document.getElementById("daily-dead").value),
        feed_kg: Number(document.getElementById("daily-feed").value),
        notes: document.getElementById("daily-notes").value.trim()
    };

    if (!payload.rec_date || !payload.day_num || payload.dead_count < 0 || payload.feed_kg < 0) {
        showFeedback("يرجى تعبئة بيانات السجل اليومي بشكل صحيح.", "error");
        return;
    }

    try {
        await fetch(`/api/batches/${currentBatchId}/daily`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        closeForm("daily-form");
        await loadDaily(currentBatchId, currentBatchLabel);
        showFeedback("تم حفظ السجل اليومي بنجاح.");
    } catch (error) {
        showFeedback("تعذر حفظ السجل اليومي.", "error");
    }
}
