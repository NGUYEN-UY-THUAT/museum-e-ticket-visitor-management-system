/* event-list.js — Sự kiện & Triển lãm (pages/event-list.html)
   USE_MOCK = false: GET /events (backend trả kèm museum_id, status, remaining); USE_MOCK = true: dữ liệu mẫu localStorage.
   Lọc theo tháng, bảo tàng, từ khóa ngay trên trình duyệt. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => Format.escape(s ?? "");
  const WEEKDAYS = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  const MONTH_ON = "px-4 py-2 rounded-xl font-label-lg text-label-lg bg-primary text-on-primary whitespace-nowrap shadow-sm transition-all";
  const MONTH_OFF = "px-4 py-2 rounded-xl font-label-lg text-label-lg bg-surface-container hover:bg-surface-container-high text-on-surface whitespace-nowrap transition-all";

  let events = [];
  let museums = {};
  let month = "all";

  const remaining = (e) => (e.remaining != null ? Number(e.remaining) : Math.max(0, Number(e.capacity) - Number(e.registered)));
  const isOpen = (e) => e.status === "upcoming" && remaining(e) > 0;
  const monthKey = (e) => String(e.start_time || "").slice(0, 7); // "2026-12"
  const time = (v) => String(v || "").slice(11, 16);

  function when(e) {
    const d = new Date(String(e.start_time).slice(0, 10) + "T00:00:00");
    const sameDay = String(e.start_time).slice(0, 10) === String(e.end_time || "").slice(0, 10);
    return `${WEEKDAYS[d.getDay()]}, ${Format.date(e.start_time.slice(0, 10))} | ${time(e.start_time)}${sameDay ? " - " + time(e.end_time) : ""}`;
  }

  function badge(e) {
    if (e.status === "finished") return ["Đã kết thúc", "bg-surface-container-highest text-on-surface-variant"];
    if (e.status === "cancelled") return ["Đã hủy", "bg-surface-container-highest text-on-surface-variant"];
    if (e.status === "ongoing") return ["Đang diễn ra", "bg-tertiary-container text-on-tertiary"];
    const left = remaining(e);
    if (left <= 0) return ["Đã đủ người (Hết chỗ)", "bg-surface-container-highest text-on-surface-variant"];
    if (left <= Math.max(5, Number(e.capacity) * 0.1)) return [`Chỉ còn ${left} chỗ`, "bg-error-container text-on-error-container"];
    return ["Đang mở đăng ký", "bg-tertiary-container text-on-tertiary"];
  }

  function card(e) {
    const m = museums[e.museum_id || 1] || {};
    const cap = Number(e.capacity) || 0;
    const reg = cap - remaining(e);
    const pct = cap ? Math.min(100, Math.round((reg / cap) * 100)) : 0;
    const [label, cls] = badge(e);
    const url = Helpers.routeUrl("EVENT_DETAIL", { id: e.id });
    const open = isOpen(e);
    return `
<article class="group flex flex-col bg-surface-container-lowest rounded-2xl overflow-hidden shadow-md hover:shadow-xl transition-all duration-300${open ? "" : " opacity-90"}">
  <div class="relative w-full h-56 overflow-hidden bg-primary">
    ${m.image_url ? `<img alt="${esc(m.name)}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500${open ? "" : " grayscale"}" src="${esc(m.image_url)}">` : ""}
    <div class="absolute inset-0 bg-gradient-to-t from-primary/80 via-transparent to-black/20"></div>
    <span class="absolute top-3 left-3 px-3 py-1 rounded-full bg-secondary text-surface-bright font-label-sm text-label-sm font-semibold tracking-wide shadow-md">Sự kiện</span>
    <span class="absolute top-3 right-3 px-3 py-1 rounded-full ${cls} font-label-sm text-label-sm font-bold flex items-center gap-1 shadow-sm">${esc(label)}</span>
    <div class="absolute bottom-3 left-3 right-3 flex items-center gap-2 text-surface-bright font-label-md text-label-md">
      <span class="material-symbols-outlined text-[16px] text-secondary-fixed">schedule</span>
      <span>${esc(when(e))}</span>
    </div>
  </div>
  <div class="p-6 flex-1 flex flex-col justify-between space-y-5">
    <div class="space-y-3">
      <div class="flex items-center gap-1.5 text-on-surface-variant font-label-sm text-label-sm">
        <span class="material-symbols-outlined text-[16px] text-secondary">location_on</span>
        <span class="truncate">${esc([e.location, m.name].filter(Boolean).join(" - "))}</span>
      </div>
      <h3 class="font-headline-sm text-headline-sm text-primary group-hover:text-primary-container transition-colors line-clamp-2">${esc(e.title)}</h3>
      <p class="font-body-sm text-body-sm text-on-surface-variant line-clamp-2">${esc(e.description)}</p>
    </div>
    <div class="space-y-1.5 bg-surface-container-low p-3.5 rounded-xl">
      <div class="flex items-center justify-between font-label-sm text-label-sm">
        <span class="text-on-surface-variant">Đã đăng ký</span>
        <span class="${pct >= 90 ? "text-error" : "text-primary"} font-semibold">${reg} / ${cap} chỗ</span>
      </div>
      <div class="w-full h-2 rounded-full bg-surface-container-highest overflow-hidden">
        <div class="h-full rounded-full bg-secondary transition-all" style="width: ${pct}%"></div>
      </div>
    </div>
    <div class="pt-2 flex items-center justify-between gap-4">
      <div class="flex flex-col">
        <span class="font-label-sm text-label-sm text-on-surface-variant">Mức phí</span>
        <span class="font-label-lg text-label-lg text-primary font-bold">Miễn phí đăng ký</span>
      </div>
      <a class="px-5 py-2.5 rounded-xl ${open ? "bg-primary hover:bg-primary-container text-on-primary" : "bg-surface-container hover:bg-surface-container-high text-primary"} font-label-lg text-label-lg flex items-center gap-2 shadow-sm transition-all" href="${url}">
        <span>${open ? "Đăng ký tham gia" : "Xem chi tiết"}</span>
        <span class="material-symbols-outlined text-[16px]">arrow_forward</span>
      </a>
    </div>
  </div>
</article>`;
  }

  function renderMonths() {
    const keys = [...new Set(events.map(monthKey))].filter(Boolean).sort();
    $("monthFilterContainer").innerHTML = [["all", "Tất cả thời gian"], ...keys.map((k) => [k, `Tháng ${Number(k.slice(5))}/${k.slice(0, 4)}`])]
      .map(([k, label]) => `<button class="${k === month ? MONTH_ON : MONTH_OFF}" data-month="${k}" type="button">${label}</button>`)
      .join("");
  }

  function render() {
    const museumId = $("elMuseum").value;
    const norm = (s) => Helpers.normalizeText(s);
    const kw = norm($("elSearch").value);
    const rows = events.filter(
      (e) =>
        (month === "all" || monthKey(e) === month) &&
        (!museumId || String(e.museum_id || 1) === museumId) &&
        (!kw || norm(`${e.title} ${e.location} ${e.description}`).includes(kw))
    );
    $("elCount").textContent = rows.length + " sự kiện";
    $("eventsGrid").innerHTML = rows.length
      ? rows.map(card).join("")
      : '<p class="font-body-md text-body-md text-on-surface-variant" style="grid-column: 1 / -1">Không có sự kiện phù hợp. Hãy chọn tháng hoặc bảo tàng khác.</p>';
  }

  try {
    events = (await EventService.list()).filter((e) => e.status !== "cancelled");
  } catch (e) {
    $("eventsGrid").innerHTML = `<p class="font-body-md text-body-md text-error">${esc(e.message || "Không tải được danh sách sự kiện")}</p>`;
    return;
  }
  // Sắp diễn ra trước (gần nhất lên đầu), sự kiện đã qua xếp cuối
  const rank = (e) => (e.status === "finished" ? 1 : 0);
  events.sort((a, b) => rank(a) - rank(b) || (rank(a) ? b.start_time.localeCompare(a.start_time) : a.start_time.localeCompare(b.start_time)));

  const ids = [...new Set(events.map((e) => e.museum_id || 1))];
  const list = await Promise.all(ids.map((id) => MuseumService.get(id).catch(() => null)));
  ids.forEach((id, i) => (museums[id] = list[i] || { name: "" }));
  $("elMuseum").innerHTML += ids.filter((id) => museums[id].name).map((id) => `<option value="${id}">${esc(museums[id].name)}</option>`).join("");

  /* Số liệu đầu trang */
  const open = events.filter((e) => e.status === "upcoming" || e.status === "ongoing");
  const cap = open.reduce((s, e) => s + Number(e.capacity || 0), 0);
  const reg = open.reduce((s, e) => s + Number(e.capacity || 0) - remaining(e), 0);
  $("elOpen").textContent = open.length;
  $("elMuseums").textContent = new Set(open.map((e) => e.museum_id || 1)).size;
  $("elFill").textContent = cap ? Math.round((reg / cap) * 100) + "%" : "0%";

  renderMonths();
  render();
  $("monthFilterContainer").addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-month]");
    if (!b) return;
    month = b.dataset.month;
    renderMonths();
    render();
  });
  $("elMuseum").addEventListener("change", render);
  $("elSearch").addEventListener("input", render);
  $("elNewsletter")?.addEventListener("submit", (ev) => {
    ev.preventDefault();
    Notify.success("Cảm ơn bạn đã đăng ký nhận bản tin di sản!");
    ev.target.reset();
  });
})();
