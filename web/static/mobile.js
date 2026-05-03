const mobileState = {
    apiBase: "",
    token: "",
    user: null,
    batches: [],
    selectedBatch: null,
    records: []
};

document.addEventListener("DOMContentLoaded", () => {
    setupMobileApp();
});

function setupMobileApp() {
    const storedApiBase = localStorage.getItem("mobile_api_base");
    // Default to the same origin as the web page (important for cloud hosting)
    const defaultApiBase = window.location.origin;
    const apiField = document.getElementById("api-base");
    apiField.value = storedApiBase || defaultApiBase;

    document.getElementById("login-form").addEventListener("submit", handleLogin);
    document.getElementById("daily-form").addEventListener("submit", handleDailySubmit);
    document.getElementById("sales-form").addEventListener("submit", handleSalesSubmit);
    document.getElementById("expenses-form").addEventListener("submit", handleExpensesSubmit);

    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    document.getElementById("sale-target").addEventListener("change", (e) => {
        const isMarket = e.target.value === "market";
        document.getElementById("lbl-sale-deaths").classList.toggle("hidden", !isMarket);
        document.getElementById("lbl-sale-price").classList.toggle("hidden", isMarket);
        document.getElementById("lbl-sale-entity").querySelector("span").textContent = isMarket ? "المكتب" : "العميل";
    });

    document.getElementById("refresh-batches-btn").addEventListener("click", loadActiveBatches);
    document.getElementById("refresh-records-btn").addEventListener("click", (e) => {
        if (mobileState.selectedBatch) loadBatchRecords(mobileState.selectedBatch.id, e.currentTarget);
    });
    document.getElementById("back-btn").addEventListener("click", () => showScreen("batches-screen"));
    document.getElementById("logout-btn").addEventListener("click", logout);

    const savedToken = localStorage.getItem("mobile_token");
    const savedUser = localStorage.getItem("mobile_user");
    if (savedToken && savedUser) {
        mobileState.token = savedToken;
        mobileState.user = JSON.parse(savedUser);
        mobileState.apiBase = apiField.value.trim();
        hydrateUserHeader();
        showScreen("batches-screen");
        loadActiveBatches();
    } else {
        showScreen("login-screen");
    }

    if ("serviceWorker" in navigator) {
        navigator.serviceWorker.register("/static/sw.js").catch(() => {});
    }
}

function showScreen(screenId) {
    const screens = document.querySelectorAll(".screen");
    const activeScreen = document.querySelector(".screen.active");

    if (activeScreen && activeScreen.id === screenId) return;

    if (activeScreen) {
        activeScreen.style.opacity = "0";
        activeScreen.style.transform = "translateY(-20px)";
        setTimeout(() => {
            activeScreen.classList.remove("active");
            const nextScreen = document.getElementById(screenId);
            nextScreen.classList.add("active");
            document.getElementById("logout-btn").classList.toggle("hidden", screenId === "login-screen");
            
            if (screenId === "daily-screen") {
                loadCostTypes(); // Load cost types when entering daily screen
                switchTab("daily"); // Reset to daily tab
            }
        }, 300);
    } else {
        const nextScreen = document.getElementById(screenId);
        nextScreen.classList.add("active");
        document.getElementById("logout-btn").classList.toggle("hidden", screenId === "login-screen");
    }
}

function switchTab(tabId) {
    document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.tab === tabId);
    });
    document.querySelectorAll(".form-screen").forEach(screen => {
        screen.classList.toggle("active", screen.id === `tab-${tabId}`);
    });
    
    // Update history title and content
    const titles = { daily: "آخر السجلات اليومية", sales: "آخر عمليات البيع", expenses: "المصاريف المسجلة" };
    document.getElementById("history-title").textContent = titles[tabId] || "السجلات";
    
    refreshHistory();
}

async function loadCostTypes() {
    try {
        const types = await apiFetch("/cost-types", { headers: getHeaders(false) });
        const select = document.getElementById("cost-code");
        select.innerHTML = '<option value="">-- اختر نوع المصروف --</option>' + 
            types.map(t => `<option value="${t.code}">${t.name_ar}</option>`).join("");
    } catch (e) {
        showFeedback("تعذر تحميل أنواع المصاريف", "error");
    }
}

function setBtnLoading(btn, isLoading, text = "يرجى الانتظار...") {
    if (isLoading) {
        btn.dataset.originalText = btn.innerHTML;
        btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> <span>${text}</span>`;
        btn.disabled = true;
        btn.style.opacity = "0.7";
    } else {
        btn.innerHTML = btn.dataset.originalText || btn.innerHTML;
        btn.disabled = false;
        btn.style.opacity = "1";
    }
}

function showFeedback(message, type = "info") {
    const el = document.getElementById("feedback");
    el.textContent = message;
    el.className = `feedback ${type}`;
    el.classList.remove("hidden");
    clearTimeout(showFeedback.timer);
    showFeedback.timer = setTimeout(() => {
        el.classList.add("hidden");
    }, 3500);
}

function formatNumber(value) {
    return Number(value || 0).toLocaleString("en-US");
}

function escapeHtml(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function getHeaders(json = true) {
    const headers = {
        Authorization: `Bearer ${mobileState.token}`
    };
    if (json) headers["Content-Type"] = "application/json";
    return headers;
}

async function apiFetch(path, options = {}) {
    const response = await fetch(`${mobileState.apiBase}${path}`, options);
    if (!response.ok) {
        let detail = "حدث خطأ أثناء الاتصال";
        try {
            const data = await response.json();
            detail = data.detail || detail;
        } catch (_error) {}
        throw new Error(detail);
    }
    return response.json();
}

async function handleLogin(event) {
    event.preventDefault();
    const btn = event.submitter;
    setBtnLoading(btn, true, "جاري الدخول...");
    
    const apiBase = document.getElementById("api-base").value.trim().replace(/\/$/, "");
    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    if (!apiBase || !username || !password) {
        showFeedback("يرجى تعبئة رابط الخادم واسم المستخدم وكلمة المرور.", "error");
        setBtnLoading(btn, false);
        return;
    }

    try {
        const body = new URLSearchParams();
        body.append("grant_type", "password");
        body.append("username", username);
        body.append("password", password);

        const response = await fetch(`${apiBase}/auth/login`, {
            method: "POST",
            headers: { "Content-Type": "application/x-www-form-urlencoded" },
            body
        });

        if (!response.ok) {
            throw new Error("اسم المستخدم أو كلمة المرور غير صحيحة");
        }

        const payload = await response.json();
        mobileState.apiBase = apiBase;
        mobileState.token = payload.access_token;
        mobileState.user = payload.user;

        localStorage.setItem("mobile_api_base", apiBase);
        localStorage.setItem("mobile_token", payload.access_token);
        localStorage.setItem("mobile_user", JSON.stringify(payload.user));

        hydrateUserHeader();
        showScreen("batches-screen");
        await loadActiveBatches();
        showFeedback("تم تسجيل الدخول بنجاح.", "success");
    } catch (error) {
        showFeedback(error.message || "تعذر تسجيل الدخول.", "error");
    } finally {
        setBtnLoading(btn, false);
    }
}

function hydrateUserHeader() {
    if (!mobileState.user) return;
    document.getElementById("user-name").textContent = mobileState.user.full_name || mobileState.user.username;
    document.getElementById("user-role").textContent = mobileState.user.role === "admin" ? "مدير" : "مشرف";
}

async function loadActiveBatches() {
    const btn = document.getElementById("refresh-batches-btn");
    setBtnLoading(btn, true, "تحميل...");
    try {
        const rows = await apiFetch("/batches/active", {
            headers: getHeaders(false)
        });
        mobileState.batches = rows;
        renderBatches();
    } catch (error) {
        showFeedback(error.message || "تعذر تحميل الدفعات النشطة.", "error");
    } finally {
        setBtnLoading(btn, false);
    }
}

function renderBatches() {
    const list = document.getElementById("batches-list");
    const empty = document.getElementById("batches-empty");
    const count = document.getElementById("batch-count");

    count.textContent = `${mobileState.batches.length} دفعة`;
    empty.classList.toggle("hidden", mobileState.batches.length !== 0);

    list.innerHTML = mobileState.batches.map((batch) => `
        <button type="button" class="batch-card${mobileState.selectedBatch && mobileState.selectedBatch.id === batch.id ? " active" : ""}" data-batch-id="${batch.id}">
            <div class="batch-head">
                <div>
                    <div class="batch-title">${escapeHtml(batch.warehouse_name || "عنبر")}</div>
                    <div class="batch-sub">دفعة ${escapeHtml(batch.batch_num || batch.id)}</div>
                </div>
                <span class="pill info">اليوم ${batch.day_num || "—"}</span>
            </div>
            <div class="grid-stats">
                <div class="stat-chip">
                    <span>الكتلة النشطة</span>
                    <strong>${formatNumber(batch.active_birds)}</strong>
                </div>
                <div class="stat-chip">
                    <span>الكتاكيت</span>
                    <strong>${formatNumber(batch.chicks)}</strong>
                </div>
            </div>
        </button>
    `).join("");

    list.querySelectorAll("[data-batch-id]").forEach((button) => {
        button.addEventListener("click", () => selectBatch(Number(button.dataset.batchId)));
    });
}

async function selectBatch(batchId) {
    const batch = mobileState.batches.find((item) => item.id === batchId);
    if (!batch) return;

    mobileState.selectedBatch = batch;
    document.getElementById("selected-batch-title").textContent = `${batch.warehouse_name || "عنبر"} - دفعة ${batch.batch_num || batch.id}`;
    document.getElementById("selected-batch-day").textContent = `اليوم ${batch.day_num || "—"}`;
    document.getElementById("selected-batch-birds").textContent = `الكتلة ${formatNumber(batch.active_birds)}`;
    renderBatches();
    showScreen("daily-screen");
    
    // Initial values
    const today = new Date().toISOString().split("T")[0];
    document.getElementById("rec-date").value = today;
    document.getElementById("sale-date").value = today;
    
    // Fetch detailed summary
    try {
        const summary = await apiFetch(`/batches/${batchId}/summary`, { headers: getHeaders(false) });
        document.getElementById("selected-batch-birds").textContent = `الكتلة ${formatNumber(summary.active)}`;
        const financeText = `التكاليف: ${formatNumber(summary.total_cost)} | الصافي: ${formatNumber(summary.net_result)}`;
        // We can show this in a new element if we want, or just update existing ones
        console.log("Batch Summary:", summary);
    } catch (e) {}

    await loadBatchRecords(batchId);
}

async function loadBatchRecords(batchId, btn = null) {
    if (btn) setBtnLoading(btn, true, "تحميل...");
    try {
        const rows = await apiFetch(`/daily/${batchId}`, {
            headers: getHeaders(false)
        });
        mobileState.records = rows;
        renderRecords();
    } catch (error) {
        showFeedback(error.message || "تعذر تحميل السجلات اليومية.", "error");
    } finally {
        if (btn) setBtnLoading(btn, false);
    }
}

function refreshHistory() {
    const activeTab = document.querySelector(".tab-btn.active").dataset.tab;
    if (activeTab === "daily") renderRecords();
    else if (activeTab === "sales") renderSalesHistory();
    else renderExpensesHistory(); // Placeholder for now or just empty
}

function renderRecords() {
    const list = document.getElementById("records-list");
    const empty = document.getElementById("records-empty");
    const rows = [...mobileState.records].sort((a, b) => String(b.rec_date).localeCompare(String(a.rec_date)));

    empty.classList.toggle("hidden", rows.length !== 0);
    list.innerHTML = rows.slice(0, 10).map((row) => `
        <div class="record-card">
            <div class="record-head">
                <div>
                    <div class="record-title">${escapeHtml(row.rec_date || "")}</div>
                    <div class="record-sub">اليوم ${escapeHtml(row.day_num || "")}</div>
                </div>
                <span class="pill success">يومي</span>
            </div>
            <div class="grid-stats">
                <div class="stat-chip">
                    <span>النفوق</span>
                    <strong>${formatNumber(row.dead_count)}</strong>
                </div>
                <div class="stat-chip">
                    <span>العلف</span>
                    <strong>${formatNumber(row.feed_kg)}</strong>
                </div>
                <div class="stat-chip">
                    <span>الماء</span>
                    <strong>${formatNumber(row.water_ltr)}</strong>
                </div>
            </div>
            ${row.notes ? `<p class="record-sub" style="margin-top:10px;">${escapeHtml(row.notes)}</p>` : ""}
        </div>
    `).join("");
}

function renderSalesHistory() {
    const list = document.getElementById("records-list");
    list.innerHTML = '<div class="empty-state"><p>سيتم عرض تاريخ المبيعات قريباً</p></div>';
}

function renderExpensesHistory() {
    const list = document.getElementById("records-list");
    list.innerHTML = '<div class="empty-state"><p>سيتم عرض تاريخ المصاريف قريباً</p></div>';
}

async function handleDailySubmit(event) {
    event.preventDefault();
    const btn = event.submitter;
    const payload = {
        batch_id: mobileState.selectedBatch.id,
        rec_date: document.getElementById("rec-date").value,
        dead_count: Number(document.getElementById("dead-count").value || 0),
        feed_kg: Number(document.getElementById("feed-kg").value || 0),
        water_ltr: Number(document.getElementById("water-ltr").value || 0),
        notes: document.getElementById("notes").value.trim()
    };
    await submitFormData("/daily", payload, btn, "تم حفظ السجل اليومي");
}

async function handleSalesSubmit(event) {
    event.preventDefault();
    const btn = event.submitter;
    const target = document.getElementById("sale-target").value;
    const isMarket = target === "market";
    
    const payload = isMarket ? {
        batch_id: mobileState.selectedBatch.id,
        sale_date: document.getElementById("sale-date").value,
        office: document.getElementById("sale-entity").value,
        qty_sent: Number(document.getElementById("sale-qty").value),
        deaths: Number(document.getElementById("sale-deaths").value || 0),
        net_val: Number(document.getElementById("sale-total").value),
        inv_num: ""
    } : {
        batch_id: mobileState.selectedBatch.id,
        sale_date: document.getElementById("sale-date").value,
        sale_type: "آجل",
        customer: document.getElementById("sale-entity").value,
        qty: Number(document.getElementById("sale-qty").value),
        price: Number(document.getElementById("sale-price").value),
        total_val: Number(document.getElementById("sale-total").value)
    };

    const endpoint = isMarket ? "/sales/market" : "/sales/farm";
    await submitFormData(endpoint, payload, btn, "تم حفظ عملية البيع");
}

async function handleExpensesSubmit(event) {
    event.preventDefault();
    const btn = event.submitter;
    const payload = {
        batch_id: mobileState.selectedBatch.id,
        cost_code: document.getElementById("cost-code").value,
        qty: Number(document.getElementById("cost-qty").value || 0),
        amount: Number(document.getElementById("cost-amount").value),
        notes: document.getElementById("cost-notes").value.trim()
    };
    if (!payload.cost_code) return showFeedback("يرجى اختيار نوع المصروف", "error");
    await submitFormData("/expenses", payload, btn, "تم حفظ المصروف");
}

async function submitFormData(endpoint, payload, btn, successMsg) {
    if (!mobileState.selectedBatch) return showFeedback("اختر دفعة أولًا.", "error");
    setBtnLoading(btn, true, "جاري الحفظ...");
    try {
        await apiFetch(endpoint, {
            method: "POST",
            headers: getHeaders(true),
            body: JSON.stringify(payload)
        });
        showFeedback(successMsg, "success");
        await loadActiveBatches();
        if (endpoint === "/daily") await loadBatchRecords(mobileState.selectedBatch.id);
        else refreshHistory();
    } catch (error) {
        showFeedback(error.message || "تعذر الحفظ.", "error");
    } finally {
        setBtnLoading(btn, false);
    }
}

function logout() {
    mobileState.token = "";
    mobileState.user = null;
    mobileState.batches = [];
    mobileState.selectedBatch = null;
    mobileState.records = [];
    localStorage.removeItem("mobile_token");
    localStorage.removeItem("mobile_user");
    showScreen("login-screen");
    document.getElementById("batches-list").innerHTML = "";
    document.getElementById("records-list").innerHTML = "";
    showFeedback("تم تسجيل الخروج.", "info");
}
