/* profile.js — Hồ sơ cá nhân & lịch sử đặt vé (pages/profile.html)
   Cần đăng nhập tài khoản khách.
   USE_MOCK = false: GET/PUT /customers/me, POST /customers/me/password, GET /customers/me/tickets.
   USE_MOCK = true : đọc / ghi bảng "customers" và "tickets" trong localStorage. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  if (!CustomerService.requireLogin()) return;
  const $ = (id) => document.getElementById(id);
  const esc = (s) => Format.escape(s ?? "");
  const E = API_CONFIG.ENDPOINTS;
  const mock = API_CONFIG.USE_MOCK;
  const today = Format.isoDate();
  const NAV_ON = "tab-nav-btn w-full flex items-center justify-between px-4 py-3 rounded-xl font-label-lg text-label-lg transition-all bg-primary-container text-on-primary";
  const NAV_OFF = "tab-nav-btn w-full flex items-center justify-between px-4 py-3 rounded-xl font-label-lg text-label-lg text-on-surface-variant hover:text-on-surface hover:bg-surface-container-low transition-all";
  const PILL_ON = "px-3.5 py-2 rounded-xl bg-primary text-on-primary font-label-sm text-label-sm font-semibold shrink-0";
  const PILL_OFF = "px-3.5 py-2 rounded-xl bg-surface-container-low hover:bg-surface-container-high text-on-surface-variant font-label-sm text-label-sm font-medium shrink-0";
  const STATUS = {
    upcoming: ["Sắp tham quan", "event_available", "bg-tertiary-container/10 text-tertiary-container", "bg-tertiary-container"],
    pending: ["Chờ thanh toán", "schedule", "bg-secondary-container/40 text-on-secondary-container", "bg-secondary"],
    used: ["Đã tham quan", "task_alt", "bg-surface-container-high text-on-surface-variant", "bg-surface-container-highest"],
    cancelled: ["Đã hủy", "cancel", "bg-error-container/30 text-error", "bg-error"],
    refunded: ["Đã hoàn tiền", "currency_exchange", "bg-error-container/30 text-error", "bg-error"],
    expired: ["Hết hạn", "history", "bg-surface-container-high text-on-surface-variant", "bg-surface-container-highest"],
  };
  const FILTERS = [
    ["all", "Tất cả"],
    ["upcoming", "Chờ tham quan"],
    ["used", "Đã tham quan"],
    ["closed", "Đã hủy / Hết hạn"],
  ];

  /* ---------- Tabs ---------- */
  function switchTab(tab) {
    $("tab-content-profile").classList.toggle("hidden", tab !== "profile");
    $("tab-content-orders").classList.toggle("hidden", tab !== "orders");
    $("nav-btn-profile").className = tab === "profile" ? NAV_ON : NAV_OFF;
    $("nav-btn-orders").className = tab === "orders" ? NAV_ON : NAV_OFF;
  }
  $("nav-btn-profile").addEventListener("click", () => switchTab("profile"));
  $("nav-btn-orders").addEventListener("click", () => switchTab("orders"));
  $("nav-btn-password").addEventListener("click", (e) => {
    e.preventDefault();
    switchTab("profile");
    $("pfPassword").scrollIntoView({ behavior: "smooth", block: "start" });
    $("pfOldPw").focus({ preventScroll: true });
  });
  $("profileLogout").addEventListener("click", (e) => {
    e.preventDefault();
    CustomerService.logout();
  });
  if (location.hash === "#orders") switchTab("orders");

  /* ---------- Hồ sơ ---------- */
  let me = CustomerService.current() || {};
  const strip = ({ password: _, ...safe }) => safe;
  try {
    me = mock ? strip(await ApiService.get(`${E.CUSTOMERS}/${me.id}`).catch(() => me)) : await ApiService.get(E.CUSTOMERS + "/me");
    localStorage.setItem(APP_CONFIG.CUSTOMER_KEY, JSON.stringify(me));
  } catch (e) {
    Notify.error(e.message || "Không tải được hồ sơ");
  }
  function fillMe() {
    const name = me.full_name || "";
    $("pfAvatar").textContent = (name.trim().split(/\s+/).pop() || "K").charAt(0).toUpperCase();
    $("pfName").textContent = name;
    $("pfEmail").textContent = me.email || "";
    $("pfSince").textContent = me.created_at ? "Thành viên từ " + Format.date(String(me.created_at).slice(0, 10)) : "Khách tham quan";
    $("pfFullName").value = name;
    $("pfEmailInput").value = me.email || "";
    $("pfPhone").value = me.phone || "";
  }
  fillMe();
  $("pfPwHint").textContent = "Nhập mật khẩu hiện tại và mật khẩu mới (ít nhất 6 ký tự). Tài khoản đăng nhập bằng Google chưa có mật khẩu thì để trống ô mật khẩu hiện tại.";

  $("pfReset").addEventListener("click", fillMe);
  $("pfForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = { full_name: $("pfFullName").value.trim(), phone: $("pfPhone").value.replace(/\s/g, "") };
    if (!data.full_name) return Notify.error("Vui lòng nhập họ tên");
    if (!Validation.phone(data.phone)) return Notify.error("Số điện thoại không hợp lệ");
    $("pfSave").disabled = true;
    $("pfSaveText").textContent = "Đang lưu...";
    try {
      if (!mock) me = await ApiService.put(E.CUSTOMERS + "/me", data);
      else {
        const dup = (await ApiService.get(E.CUSTOMERS, { phone: data.phone })).find((c) => c.phone === data.phone && c.id !== me.id);
        if (dup) throw new Error("Số điện thoại này đã được dùng cho tài khoản khác");
        me = strip(await ApiService.put(`${E.CUSTOMERS}/${me.id}`, data));
      }
      localStorage.setItem(APP_CONFIG.CUSTOMER_KEY, JSON.stringify(me));
      fillMe();
      PublicNavbar.render();
      Notify.success("Đã lưu thông tin tài khoản");
    } catch (err) {
      Notify.error(err.message || "Không lưu được thông tin");
    } finally {
      $("pfSave").disabled = false;
      $("pfSaveText").textContent = "Lưu thay đổi hồ sơ";
    }
  });

  /* ---------- Đổi mật khẩu ---------- */
  $("pfPwForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const oldPw = $("pfOldPw").value;
    const newPw = $("pfNewPw").value;
    if (newPw.length < 6) return Notify.error("Mật khẩu mới cần ít nhất 6 ký tự");
    if (newPw !== $("pfNewPw2").value) return Notify.error("Mật khẩu nhập lại không khớp");
    $("pfPwSave").disabled = true;
    try {
      if (!mock) await ApiService.post(E.CUSTOMERS + "/me/password", { old_password: oldPw, new_password: newPw });
      else {
        const c = await ApiService.get(`${E.CUSTOMERS}/${me.id}`);
        if (c.password && c.password !== oldPw) throw new Error("Mật khẩu hiện tại không đúng");
        await ApiService.put(`${E.CUSTOMERS}/${me.id}`, { password: newPw });
      }
      $("pfPwForm").reset();
      Notify.success("Đã đổi mật khẩu");
    } catch (err) {
      Notify.error(err.message || "Không đổi được mật khẩu");
    } finally {
      $("pfPwSave").disabled = false;
    }
  });

  /* ---------- Lịch sử đặt vé ---------- */
  let tickets = [];
  let filter = "all";
  const museums = {};
  const state = (t) => {
    if ((t.status === "paid" || t.status === "pending") && t.visit_date < today) return "expired";
    if (t.status === "paid") return "upcoming";
    return t.status;
  };
  const matches = (t, f) => {
    const s = state(t);
    if (f === "all") return true;
    if (f === "upcoming") return s === "upcoming" || s === "pending";
    if (f === "used") return s === "used";
    return ["cancelled", "refunded", "expired"].includes(s);
  };

  try {
    if (!mock) tickets = await ApiService.get(E.CUSTOMERS + "/me/tickets");
    else {
      const [list, types] = await Promise.all([TicketService.list({ email: me.email }), TicketService.types()]);
      tickets = list
        .filter((t) => t.email === me.email)
        .map((t) => ({ ...t, type_name: types.find((x) => x.id === t.ticket_type_id)?.name || "Vé tham quan" }))
        .sort((a, b) => b.id - a.id);
    }
  } catch (e) {
    Notify.error(e.message || "Không tải được lịch sử đặt vé");
  }
  const ids = [...new Set(tickets.map((t) => t.museum_id || 1))];
  (await Promise.all(ids.map((id) => MuseumService.get(id).catch(() => ({}))))).forEach((m, i) => (museums[ids[i]] = m));

  $("pfTicketCount").textContent = tickets.length;
  $("pfOrderCount").textContent = tickets.length + " vé";
  $("pfVisited").textContent = new Set(tickets.filter((t) => t.status === "used").map((t) => t.museum_id || 1)).size + " bảo tàng đã đến";

  function row(t) {
    const s = state(t);
    const [label, icon, pill, bar] = STATUS[s] || [s, "info", "bg-surface-container text-on-surface-variant", "bg-surface-container-highest"];
    const name = t.museum_name || museums[t.museum_id || 1]?.name || "Bảo tàng";
    const faded = ["cancelled", "refunded", "expired"].includes(s);
    return `
<div class="bg-surface-container-lowest rounded-2xl p-6 shadow-sm hover:shadow-md transition-shadow relative overflow-hidden${faded ? " opacity-90" : ""}">
  <div class="absolute left-0 top-0 bottom-0 w-1.5 ${bar}"></div>
  <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
    <div class="space-y-2">
      <div class="flex flex-wrap items-center gap-2.5">
        <span class="font-title-md text-title-md text-primary font-bold">${esc(t.code)}</span>
        <span class="inline-flex items-center gap-1 px-3 py-1 rounded-full ${pill} font-label-sm text-label-sm font-semibold">
          <span class="material-symbols-outlined text-[14px]">${icon}</span><span>${esc(label)}</span>
        </span>
        ${t.created_at ? `<span class="font-label-sm text-label-sm text-on-surface-variant">Ngày đặt: ${Format.date(String(t.created_at).slice(0, 10))}</span>` : ""}
      </div>
      <h4 class="font-headline-sm text-headline-sm ${faded ? "text-outline" : "text-primary"} font-semibold">${esc(name)}</h4>
      <div class="flex flex-wrap items-center gap-x-6 gap-y-2 font-body-sm text-body-sm text-on-surface-variant pt-1">
        <div class="flex items-center gap-1.5"><span class="material-symbols-outlined text-[18px] text-secondary">calendar_today</span><span>Suất vào: <strong>${esc(t.time_slot || "Cả ngày")} | ${Format.date(t.visit_date)}</strong></span></div>
        <div class="flex items-center gap-1.5"><span class="material-symbols-outlined text-[18px] text-secondary">group</span><span>Số lượng: <strong>${Number(t.quantity)} vé</strong> (${esc(t.type_name || "Vé tham quan")})</span></div>
      </div>
    </div>
    <div class="flex flex-col sm:flex-row lg:flex-col items-start lg:items-end justify-between gap-4 shrink-0 pt-4 lg:pt-0">
      <div class="text-left lg:text-right">
        <span class="font-label-sm text-label-sm text-on-surface-variant">${s === "pending" ? "Cần thanh toán" : "Tổng tiền"}</span>
        <div class="font-headline-md text-headline-md text-primary font-bold">${Number(t.total) ? Format.number(t.total) + " đ" : "Miễn phí"}</div>
      </div>
      <a class="flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl ${faded ? "bg-surface-container-high text-primary hover:bg-surface-container-highest" : "bg-primary text-on-primary hover:bg-primary-container"} font-label-md text-label-md font-semibold transition-all shadow-sm" href="${Helpers.routeUrl("TICKET_DETAIL", { code: t.code })}">
        <span class="material-symbols-outlined text-[18px]">${faded ? "receipt_long" : "qr_code_2"}</span><span>${faded ? "Xem chi tiết" : "Chi tiết & mã QR"}</span>
      </a>
    </div>
  </div>
</div>`;
  }

  function render() {
    const kw = Helpers.normalizeText($("pfSearch").value);
    $("pfFilters").innerHTML = FILTERS.map(
      ([k, label]) => `<button class="${k === filter ? PILL_ON : PILL_OFF}" data-filter="${k}" type="button">${label} (${tickets.filter((t) => matches(t, k)).length})</button>`
    ).join("");
    const rows = tickets.filter((t) => matches(t, filter) && (!kw || Helpers.normalizeText(`${t.code} ${t.museum_name || museums[t.museum_id || 1]?.name || ""}`).includes(kw)));
    $("pfOrders").innerHTML = rows.length
      ? rows.map(row).join("")
      : `<div class="bg-surface-container-lowest rounded-2xl p-8 shadow-sm text-center space-y-3">
           <p class="font-body-md text-body-md text-on-surface-variant">${tickets.length ? "Không có vé phù hợp." : "Bạn chưa đặt vé nào."}</p>
           <a class="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-primary text-on-primary hover:bg-primary-container font-label-md text-label-md font-semibold" href="museums.html">Khám phá &amp; đặt vé</a>
         </div>`;
  }
  $("pfFilters").addEventListener("click", (e) => {
    const b = e.target.closest("[data-filter]");
    if (!b) return;
    filter = b.dataset.filter;
    render();
  });
  $("pfSearch").addEventListener("input", render);
  render();
})();
