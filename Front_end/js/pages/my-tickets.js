/* my-tickets.js — Vé của tôi (pages/my-tickets.html)
   Cần đăng nhập tài khoản khách. USE_MOCK = false: GET /customers/me/tickets (backend trả kèm type_name, museum_name, qr_url).
   USE_MOCK = true: lọc vé mẫu trong localStorage theo email của tài khoản.
   Các hàm switchTicketTab / openQrModal / closeQrModal được gọi từ onclick trong HTML nên để ở phạm vi toàn cục. */

PublicNavbar.render();
SiteFooter.render();

const MyTickets = (function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => Format.escape(s ?? "");
  const money = (v) => (Number(v) ? Format.number(v) + " đ" : "Miễn phí");
  const today = Format.isoDate();
  const WEEKDAYS = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  const STATUS = {
    paid: "Chưa sử dụng • Hợp lệ",
    pending: "Chờ thanh toán tại quầy",
    used: "Đã sử dụng",
    cancelled: "Đã hủy",
    refunded: "Đã hoàn tiền",
    expired: "Hết hạn",
  };
  const TAB_ON = "tab-btn flex items-center gap-2 px-5 py-2.5 rounded-lg bg-primary text-on-primary font-label-lg text-label-lg shadow-sm transition-all duration-200";
  const TAB_OFF = "tab-btn flex items-center gap-2 px-5 py-2.5 rounded-lg text-on-surface-variant hover:text-primary font-label-lg text-label-lg transition-all duration-200";
  const CNT_ON = "ml-1 px-2 py-0.5 rounded-full bg-secondary-fixed text-on-secondary-fixed font-label-sm text-label-sm font-bold";
  const CNT_OFF = "ml-1 px-2 py-0.5 rounded-full bg-surface-container text-on-surface-variant font-label-sm text-label-sm";
  const EMPTY = {
    upcoming: "Bạn chưa có vé tham quan sắp tới nào",
    used: "Bạn chưa sử dụng vé nào",
    expired: "Không có vé đã hủy hoặc hết hạn",
  };

  let tickets = [];
  let tab = "upcoming";
  let museums = {};

  /** Vé thuộc tab nào */
  function group(t) {
    if (t.status === "used") return "used";
    if ((t.status === "paid" || t.status === "pending") && t.visit_date >= today) return "upcoming";
    return "expired";
  }

  function dateLabel(iso) {
    const d = new Date(iso + "T00:00:00");
    return `${WEEKDAYS[d.getDay()]}, ${Format.date(iso)}`;
  }
  function daysLeft(iso) {
    const n = Math.round((new Date(iso + "T00:00:00") - new Date(today + "T00:00:00")) / 86400000);
    return n <= 0 ? "Hôm nay" : `Còn ${n} ngày nữa`;
  }

  async function load() {
    if (!API_CONFIG.USE_MOCK) return ApiService.get(API_CONFIG.ENDPOINTS.CUSTOMERS + "/me/tickets");
    const me = CustomerService.current() || {};
    const [list, types] = await Promise.all([TicketService.list({ email: me.email }), TicketService.types()]);
    return list
      .filter((t) => t.email === me.email)
      .map((t) => ({ ...t, type_name: types.find((x) => x.id === t.ticket_type_id)?.name || "Vé tham quan" }))
      .sort((a, b) => b.id - a.id);
  }

  /** Thông tin bảo tàng (ảnh, địa chỉ) cho thẻ vé; lỗi thì bỏ qua */
  async function loadMuseums() {
    const ids = [...new Set(tickets.map((t) => t.museum_id || 1))];
    const list = await Promise.all(ids.map((id) => MuseumService.get(id).catch(() => null)));
    ids.forEach((id, i) => (museums[id] = list[i] || {}));
  }

  function card(t) {
    const m = museums[t.museum_id || 1] || {};
    const name = t.museum_name || m.name || "Bảo tàng";
    const g = group(t);
    const active = g === "upcoming";
    const slot = t.time_slot || "Cả ngày";
    const detail = Helpers.routeUrl("TICKET_DETAIL", { code: t.code });
    const img = m.image_url
      ? `<img alt="${esc(name)}" class="w-full h-full object-cover object-center${active ? "" : " grayscale contrast-75 brightness-95"}" src="${esc(m.image_url)}">`
      : "";
    const badge = active
      ? `<span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full ${t.status === "pending" ? "bg-secondary text-surface-bright" : "bg-tertiary-container text-on-tertiary"} font-label-sm text-label-sm font-semibold tracking-wide shadow-md">${esc(STATUS[t.status])}</span>
         <span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-secondary text-surface-bright font-label-sm text-label-sm font-medium shadow-sm"><span class="material-symbols-outlined text-[14px]">timer</span>${daysLeft(t.visit_date)}</span>`
      : `<span class="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-surface-container-highest text-on-surface-variant font-label-sm text-label-sm font-semibold shadow-sm">${esc(STATUS[t.status] || (t.status === "paid" ? "Hết hạn" : t.status))}</span>`;
    const actions = active
      ? `<button class="w-full py-2.5 px-4 rounded-xl bg-primary text-on-primary hover:bg-primary-container transition-colors font-label-lg text-label-lg flex items-center justify-center gap-2 shadow-sm" data-qr="${esc(t.code)}" type="button">
           <span class="material-symbols-outlined text-[18px] text-secondary-fixed">qr_code</span><span>Xem vé QR</span></button>
         <div class="grid grid-cols-2 gap-2 w-full">
           <a class="py-2 px-2.5 rounded-xl bg-surface-container-lowest hover:bg-surface-container text-on-surface font-label-sm text-label-sm flex items-center justify-center gap-1.5 transition-colors shadow-sm" href="${detail}">
             <span class="material-symbols-outlined text-[16px] text-secondary">info</span><span>Chi tiết</span></a>
           <a class="py-2 px-2.5 rounded-xl bg-surface-container-lowest hover:bg-surface-container text-on-surface font-label-sm text-label-sm flex items-center justify-center gap-1.5 transition-colors shadow-sm" href="${Helpers.routeUrl("TICKET_CHANGE", { code: t.code })}">
             <span class="material-symbols-outlined text-[16px] text-primary">edit_calendar</span><span>Đổi / Hủy</span></a>
         </div>`
      : `<a class="w-full py-2.5 px-4 rounded-xl bg-surface-container-lowest hover:bg-surface-container text-primary transition-colors font-label-lg text-label-lg flex items-center justify-center gap-2 shadow-sm" href="${detail}">
           <span class="material-symbols-outlined text-[18px]">info</span><span>Xem chi tiết</span></a>
         ${t.status === "used" ? `<a class="w-full py-2.5 px-4 rounded-xl bg-primary text-on-primary hover:bg-primary-container transition-colors font-label-lg text-label-lg flex items-center justify-center gap-2 shadow-sm" href="${Helpers.routeUrl("SURVEY", { code: t.code })}"><span class="material-symbols-outlined text-[18px] text-secondary-fixed">rate_review</span><span>Đánh giá chuyến đi</span></a>` : ""}`;

    return `
<article class="relative ${active ? "bg-surface-container-lowest shadow-[0_4px_20px_-2px_rgba(31,58,95,0.06),0_12px_32px_-4px_rgba(200,162,90,0.08)]" : "bg-surface-container-low/70 shadow-sm opacity-90 hover:opacity-100"} rounded-2xl overflow-hidden transition-all duration-300">
  ${active ? '<div class="h-1.5 w-full bg-gradient-to-r from-secondary via-secondary-fixed to-primary"></div>' : ""}
  <div class="grid grid-cols-1 lg:grid-cols-12 items-stretch">
    <div class="lg:col-span-4 relative min-h-[200px] lg:min-h-full overflow-hidden ${active ? "bg-primary" : "bg-surface-container-highest"}">
      ${img}
      <div class="absolute inset-0 bg-gradient-to-t ${active ? "from-primary/95 via-primary/30" : "from-inverse-surface/90 via-inverse-surface/40"} to-transparent"></div>
      <div class="absolute top-4 left-4 flex flex-wrap gap-2">${badge}</div>
      <div class="absolute bottom-4 left-4 right-4 text-surface-bright">
        <h3 class="font-headline-sm text-headline-sm text-surface-bright font-bold leading-snug drop-shadow-sm">${esc(name)}</h3>
        ${m.address ? `<p class="font-body-sm text-body-sm text-surface-container-high/90 flex items-center gap-1.5 mt-1"><span class="material-symbols-outlined text-[16px] text-secondary-fixed">pin_drop</span>${esc(m.address)}</p>` : ""}
      </div>
    </div>
    <div class="lg:col-span-5 p-6 lg:p-7 flex flex-col justify-between bg-surface-container-lowest">
      <div class="space-y-4">
        <div class="flex items-center justify-between pb-3 bg-surface-container-low/60 px-3.5 py-2.5 rounded-xl">
          <div class="flex items-center gap-2">
            <span class="material-symbols-outlined text-primary text-[20px]">calendar_clock</span>
            <div>
              <p class="font-label-sm text-label-sm text-on-surface-variant">Lịch hẹn tham quan</p>
              <p class="font-title-md text-title-md text-primary font-bold">${dateLabel(t.visit_date)}</p>
            </div>
          </div>
          <div class="text-right">
            <span class="font-label-sm text-label-sm text-on-surface-variant">Khung giờ</span>
            <p class="font-label-lg text-label-lg text-secondary font-bold">${esc(slot)}</p>
          </div>
        </div>
        <div class="grid grid-cols-3 gap-2">
          <div class="bg-surface-container-low p-2.5 rounded-xl text-center" style="grid-column: span 2 / span 2">
            <p class="font-label-sm text-label-sm text-on-surface-variant">Loại vé</p>
            <p class="font-title-md text-title-md text-primary font-bold">${esc(t.type_name || "Vé tham quan")}</p>
          </div>
          <div class="bg-surface-container-low p-2.5 rounded-xl text-center">
            <p class="font-label-sm text-label-sm text-on-surface-variant">Số khách</p>
            <p class="font-title-md text-title-md text-primary font-bold">${Number(t.quantity)} vé</p>
          </div>
        </div>
      </div>
      <div class="pt-5 mt-4 flex items-center justify-between bg-surface-container-lowest">
        <div>
          <span class="font-label-sm text-label-sm text-on-surface-variant">Mã vé</span>
          <p class="font-title-md text-title-md text-primary font-mono font-bold tracking-tight">${esc(t.code)}</p>
        </div>
        <div class="text-right">
          <span class="font-label-sm text-label-sm text-on-surface-variant">${t.status === "pending" ? "Cần thanh toán" : "Tổng tiền"}</span>
          <p class="font-headline-sm text-headline-sm text-primary font-bold tracking-tight">${money(t.total)}</p>
        </div>
      </div>
    </div>
    <div class="lg:col-span-3 p-6 lg:p-7 bg-surface-container-low/70 flex flex-col justify-between items-center text-center relative gap-4">
      ${active ? `<div class="p-3 bg-surface-container-lowest rounded-2xl shadow-sm inline-block cursor-pointer" data-qr="${esc(t.code)}" title="Chạm để phóng to mã QR"><div class="w-28 h-28 flex items-center justify-center" data-qr-thumb="${esc(t.code)}"></div></div>` : ""}
      <div class="w-full space-y-2">${actions}</div>
    </div>
  </div>
</article>`;
  }

  function render() {
    const kw = ($("mtSearch").value || "").trim().toLowerCase();
    const counts = { upcoming: 0, used: 0, expired: 0 };
    tickets.forEach((t) => counts[group(t)]++);
    Object.keys(counts).forEach((k) => {
      $("cnt-" + k).textContent = counts[k];
      $("cnt-" + k).className = k === tab ? CNT_ON : CNT_OFF;
      $("tab-" + k).className = k === tab ? TAB_ON : TAB_OFF;
    });

    const rows = tickets.filter((t) => group(t) === tab && (!kw || `${t.code} ${t.museum_name || museums[t.museum_id || 1]?.name || ""} ${t.type_name}`.toLowerCase().includes(kw)));
    $("mtList").innerHTML = rows.map(card).join("");
    $("mtEmpty").classList.toggle("hidden", rows.length > 0);
    $("mtEmptyTitle").textContent = kw ? "Không tìm thấy vé phù hợp" : EMPTY[tab];

    rows.filter((t) => group(t) === "upcoming").forEach((t) => {
      const el = document.querySelector(`[data-qr-thumb="${CSS.escape(t.code)}"]`);
      if (t.status === "pending") el.innerHTML = '<span class="material-symbols-outlined text-[36px] text-on-surface-variant">lock_clock</span>';
      else BookingService.renderQr(el, t, 112);
    });
  }

  function find(code) {
    return tickets.find((t) => t.code === code);
  }

  return {
    async init() {
      if (!CustomerService.requireLogin()) return;
      try {
        tickets = await load();
      } catch (e) {
        $("mtList").innerHTML = `<p class="font-body-md text-body-md text-error">${esc(e.message || "Không tải được danh sách vé")}</p>`;
        return;
      }
      await loadMuseums();
      $("mtReady").textContent = tickets.filter((t) => t.status === "paid" && t.visit_date >= today).length + " vé";
      $("mtVisited").textContent = new Set(tickets.filter((t) => t.status === "used").map((t) => t.museum_id || 1)).size + " điểm";
      if (!tickets.some((t) => group(t) === "upcoming") && tickets.length) tab = tickets.some((t) => group(t) === "used") ? "used" : "expired";
      render();
      $("mtSearch").addEventListener("input", render);
      $("mtList").addEventListener("click", (e) => {
        const b = e.target.closest("[data-qr]");
        if (b) openQrModal(b.dataset.qr);
      });
    },
    setTab(t) {
      tab = t;
      render();
    },
    find,
  };
})();

function switchTicketTab(tabType) {
  MyTickets.setTab(tabType);
}

function openQrModal(code) {
  const t = MyTickets.find(code);
  if (!t) return;
  document.getElementById("modalTicketCode").textContent = t.code;
  document.getElementById("modalMuseumTitle").textContent = t.museum_name || "Vé tham quan";
  document.getElementById("modalTimeSlot").textContent = `${Format.date(t.visit_date)} | ${t.time_slot || "Cả ngày"} · ${t.type_name || ""} x${t.quantity}`;
  document.getElementById("modalDetail").href = Helpers.routeUrl("TICKET_DETAIL", { code: t.code });
  const qr = document.getElementById("modalQr");
  if (t.status === "pending") qr.innerHTML = '<p class="font-body-sm text-body-sm text-on-surface-variant">Mã QR được kích hoạt sau khi thanh toán tại quầy.</p>';
  else BookingService.renderQr(qr, t, 192);

  const modal = document.getElementById("qrModal");
  const card = document.getElementById("qrModalCard");
  modal.classList.remove("opacity-0", "pointer-events-none");
  card.classList.remove("scale-95");
  card.classList.add("scale-100");
}

function closeQrModal() {
  const modal = document.getElementById("qrModal");
  const card = document.getElementById("qrModalCard");
  modal.classList.add("opacity-0", "pointer-events-none");
  card.classList.remove("scale-100");
  card.classList.add("scale-95");
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeQrModal();
});
document.getElementById("qrModal").addEventListener("click", (e) => {
  if (e.target.id === "qrModal") closeQrModal();
});

MyTickets.init();
