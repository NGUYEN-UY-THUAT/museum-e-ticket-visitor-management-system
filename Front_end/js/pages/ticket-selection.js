/* ticket-selection.js — Bước 1 đặt vé: chọn ngày, khung giờ, loại vé (pages/ticket-selection.html)
   Dữ liệu thật: bảo tàng (?museum_id=), loại vé, chỗ trống từng khung giờ. Đơn đang chọn lưu qua BookingService.saveDraft. */

PublicNavbar.render();
SiteFooter.render();

(function () {
  const $ = (id) => document.getElementById(id);
  const WEEKDAYS = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  const money = (v) => Format.number(v);

  // Lớp CSS lấy đúng từ thiết kế Stitch (đã có trong utilities.css)
  const CLS = {
    pad: "p-2 sm:p-3 text-center rounded-xl bg-surface-container-lowest text-outline-variant/60 font-body-sm text-body-sm pointer-events-none",
    day: "p-2 sm:p-3 text-center rounded-xl bg-surface-container-low/50 hover:bg-surface-container text-on-surface-variant font-body-sm text-body-sm transition-all flex flex-col items-center justify-center gap-1",
    today: "p-2 sm:p-3 text-center rounded-xl bg-surface-container hover:bg-surface-container-high text-primary font-body-sm text-body-sm transition-all flex flex-col items-center justify-center gap-1 relative shadow-inner",
    selected: "p-2 sm:p-3 text-center rounded-xl bg-primary text-on-primary font-body-sm text-body-sm transition-all flex flex-col items-center justify-center gap-1 shadow-md scale-105 ring-2 ring-secondary/80",
    closed: "p-2 sm:p-3 text-center rounded-xl bg-surface-container-high/40 text-outline/60 font-body-sm text-body-sm cursor-not-allowed flex flex-col items-center justify-center",
    slotOn: "relative flex flex-col p-4 rounded-xl cursor-pointer transition-all bg-primary/5 ring-2 ring-primary shadow-sm hover:shadow-md",
    slotOff: "relative flex flex-col p-4 rounded-xl cursor-pointer transition-all bg-surface-container-low/70 hover:bg-surface-container hover:scale-[1.01] shadow-none",
    slotFull: "relative flex flex-col p-4 rounded-xl bg-surface-container-high/50 opacity-60 cursor-not-allowed",
  };

  const state = { museum: null, types: [], qty: {}, date: null, slot: null, slots: [], month: null, opt: null };

  const todayIso = Format.isoDate();
  const lastIso = () => {
    const d = new Date();
    d.setDate(d.getDate() + (state.opt?.booking_days_ahead || 60));
    return Format.isoDate(d);
  };
  const isOpen = (iso) => !Array.isArray(state.museum?.open_days) || state.museum.open_days.includes(new Date(iso + "T00:00").getDay());
  const slotPart = (slot) => {
    const h = parseInt(slot, 10);
    return h < 12 ? "Buổi sáng" : h < 15 ? "Buổi chiều" : "Cuối chiều";
  };
  const remainingOf = (c) => (c ? c.remaining ?? Math.max(0, c.capacity - c.booked) : 0);

  /* ---------- Lịch chọn ngày ---------- */
  function renderCalendar() {
    const m = state.month; // ngày 1 của tháng đang xem
    $("calMonth").textContent = `Tháng ${String(m.getMonth() + 1).padStart(2, "0")}, ${m.getFullYear()}`;
    const first = (m.getDay() + 6) % 7; // lịch bắt đầu từ Thứ Hai
    const days = new Date(m.getFullYear(), m.getMonth() + 1, 0).getDate();
    let html = "";
    for (let i = 0; i < first; i++) html += `<div class="${CLS.pad}">&nbsp;</div>`;
    for (let d = 1; d <= days; d++) {
      const iso = Format.isoDate(new Date(m.getFullYear(), m.getMonth(), d));
      const dd = String(d).padStart(2, "0");
      if (iso < todayIso || iso > lastIso()) html += `<div class="${CLS.pad}">${dd}</div>`;
      else if (!isOpen(iso)) html += `<div class="${CLS.closed}"><span>${dd}</span><span class="font-label-sm text-[9px] text-error">Đóng</span></div>`;
      else if (iso === state.date)
        html += `<button class="${CLS.selected}" type="button" data-date="${iso}"><span class="font-bold text-[17px]">${dd}</span><div class="flex items-center gap-1"><span class="w-1.5 h-1.5 rounded-full bg-secondary-fixed"></span><span class="font-label-sm text-[9px] text-secondary-fixed font-semibold uppercase">Đang chọn</span></div></button>`;
      else if (iso === todayIso) html += `<button class="${CLS.today}" type="button" data-date="${iso}"><span class="font-bold">${dd}</span><span class="font-label-sm text-[9px] text-secondary font-semibold">Hôm nay</span></button>`;
      else html += `<button class="${CLS.day}" type="button" data-date="${iso}"><span class="font-medium">${dd}</span><span class="w-1.5 h-1.5 rounded-full bg-tertiary-fixed-dim"></span></button>`;
    }
    $("calDays").innerHTML = html;
    const now = new Date();
    $("calPrev").disabled = m <= new Date(now.getFullYear(), now.getMonth(), 1);
    $("calNext").disabled = Format.isoDate(new Date(m.getFullYear(), m.getMonth() + 1, 1)) > lastIso();
  }

  async function chooseDate(iso) {
    state.date = iso;
    state.slot = null;
    renderCalendar();
    renderSummary();
    $("slotList").innerHTML = `<p class="font-body-sm text-body-sm text-on-surface-variant">Đang tải khung giờ...</p>`;
    try {
      state.slots = await BookingService.slots(state.museum, iso);
    } catch (e) {
      state.slots = [];
      Notify.error(e.message);
    }
    renderSlots();
  }

  /* ---------- Khung giờ ---------- */
  function renderSlots() {
    if (!state.date) {
      $("slotList").innerHTML = `<p class="font-body-sm text-body-sm text-on-surface-variant">Hãy chọn ngày tham quan trước.</p>`;
      return;
    }
    $("slotList").innerHTML =
      state.slots
        .map((c) => {
          const remaining = remainingOf(c);
          if (c.locked || c.closed || remaining <= 0) {
            const why = c.closed ? "Bảo tàng đóng cửa" : c.locked ? "Tạm khóa" : "Hết chỗ - Đủ lượng khách";
            return `<div class="${CLS.slotFull}"><div class="flex items-center justify-between mb-2"><span class="font-title-md text-title-md font-semibold text-outline line-through">${c.slot}</span><span class="material-symbols-outlined text-outline text-[20px]">block</span></div><span class="font-label-sm text-label-sm text-outline mb-2">${slotPart(c.slot)}</span><div class="mt-auto"><span class="inline-flex items-center gap-1 font-label-sm text-label-sm font-medium px-2 py-0.5 rounded-full bg-error-container text-on-error-container">${why}</span></div></div>`;
          }
          const on = c.slot === state.slot;
          const pill =
            remaining < 15
              ? `<span class="inline-flex items-center gap-1 font-label-sm text-label-sm font-semibold px-2.5 py-1 rounded-full bg-secondary-container/40 text-on-secondary-container"><span class="w-1.5 h-1.5 rounded-full bg-secondary"></span>Còn ${remaining} chỗ</span>`
              : `<span class="inline-flex items-center gap-1 font-label-sm text-label-sm font-semibold px-2.5 py-1 rounded-full bg-tertiary-container/15 text-tertiary-container"><span class="w-1.5 h-1.5 rounded-full bg-tertiary-container"></span>Còn ${remaining} chỗ</span>`;
          return `<label class="${on ? CLS.slotOn : CLS.slotOff}"><input ${on ? "checked" : ""} class="sr-only" name="timeslot" type="radio" value="${c.slot}">
          <div class="flex items-center justify-between mb-2"><span class="font-title-md text-title-md ${on ? "font-bold text-primary" : "font-semibold text-on-surface"}">${c.slot}</span><span class="material-symbols-outlined ${on ? "text-primary" : "text-outline-variant"} text-[20px]">${on ? "check_circle" : "radio_button_unchecked"}</span></div>
          <span class="font-label-sm text-label-sm text-on-surface-variant mb-2">${slotPart(c.slot)}</span><div class="mt-auto">${pill}</div></label>`;
        })
        .join("") || `<p class="font-body-sm text-body-sm text-on-surface-variant">Không có khung giờ nào cho ngày này.</p>`;
  }

  /* ---------- Loại vé ---------- */
  function renderTypes() {
    $("typeList").innerHTML =
      state.types
        .map(
          (t) => `<div class="py-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div class="flex-1">
          <div class="flex items-center gap-2"><h3 class="font-title-md text-title-md text-primary font-bold">${Format.escape(t.name)}</h3>${Number(t.price) === 0 ? `<span class="font-label-sm text-label-sm px-2 py-0.5 rounded bg-surface-container-high text-on-surface-variant">Miễn phí</span>` : ""}</div>
          <p class="font-body-sm text-body-sm text-on-surface-variant mt-0.5">${Format.escape(t.description || "")}</p>
          <div class="font-headline-sm text-headline-sm text-primary font-bold mt-1">${money(t.price)} <span class="font-body-sm text-body-sm font-normal text-on-surface-variant">VNĐ / vé</span></div>
        </div>
        <div class="flex items-center gap-3 self-end sm:self-auto bg-surface-container-low p-1.5 rounded-xl">
          <button aria-label="Giảm ${Format.escape(t.name)}" class="w-9 h-9 rounded-lg bg-surface-container-lowest hover:bg-surface-container-high text-primary flex items-center justify-center shadow-sm transition-all" data-type="${t.id}" data-step="-1" type="button"><span class="material-symbols-outlined text-[18px]">remove</span></button>
          <span class="w-8 text-center font-title-md text-title-md text-primary font-bold">${state.qty[t.id] || 0}</span>
          <button aria-label="Tăng ${Format.escape(t.name)}" class="w-9 h-9 rounded-lg bg-primary hover:bg-primary-container text-on-primary flex items-center justify-center shadow-sm transition-all" data-type="${t.id}" data-step="1" type="button"><span class="material-symbols-outlined text-[18px]">add</span></button>
        </div></div>`,
        )
        .join("") || `<p class="py-5 font-body-sm text-body-sm text-on-surface-variant">Bảo tàng chưa mở bán vé.</p>`;
  }

  const totalQty = () => Object.values(state.qty).reduce((s, n) => s + n, 0);
  const lines = () => state.types.filter((t) => state.qty[t.id] > 0).map((t) => ({ ticket_type_id: t.id, name: t.name, price: Number(t.price), qty: state.qty[t.id] }));

  /* ---------- Tóm tắt đơn ---------- */
  function renderSummary() {
    const ls = lines();
    $("sumLines").innerHTML =
      ls.map((l) => `<div class="flex items-center justify-between font-body-sm text-body-sm"><span class="text-on-surface">${l.qty}x ${Format.escape(l.name)}</span><span class="text-primary font-semibold">${money(l.price * l.qty)} đ</span></div>`).join("") ||
      `<p class="font-body-sm text-body-sm text-on-surface-variant">Chưa chọn vé nào</p>`;
    $("order-grand-total").textContent = money(ls.reduce((s, l) => s + l.price * l.qty, 0));
    $("banner-total-tickets").textContent = `${totalQty()} vé`;
    $("sumDate").textContent = state.date ? Format.date(state.date + "T00:00") : "--/--/----";
    $("sumWeekday").textContent = state.date ? WEEKDAYS[new Date(state.date + "T00:00").getDay()] : "";
    $("sumSlot").textContent = state.slot || "Chưa chọn";
    $("sumSlotPart").textContent = state.slot ? slotPart(state.slot) : "";
    const cell = state.slots.find((c) => c.slot === state.slot);
    $("slotBanner").textContent = cell ? `Khung giờ ${cell.slot} còn ${remainingOf(cell)} chỗ khả dụng` : "Vui lòng chọn ngày và khung giờ";
  }

  /* ---------- Sự kiện ---------- */
  $("calDays").addEventListener("click", (e) => {
    const b = e.target.closest("[data-date]");
    if (b) chooseDate(b.dataset.date);
  });
  $("calPrev").addEventListener("click", () => {
    state.month = new Date(state.month.getFullYear(), state.month.getMonth() - 1, 1);
    renderCalendar();
  });
  $("calNext").addEventListener("click", () => {
    state.month = new Date(state.month.getFullYear(), state.month.getMonth() + 1, 1);
    renderCalendar();
  });
  $("slotList").addEventListener("change", (e) => {
    if (e.target.name !== "timeslot") return;
    state.slot = e.target.value;
    renderSlots();
    renderSummary();
  });
  $("typeList").addEventListener("click", (e) => {
    const b = e.target.closest("[data-type]");
    if (!b) return;
    const id = Number(b.dataset.type);
    const step = Number(b.dataset.step);
    const next = (state.qty[id] || 0) + step;
    const max = state.opt.max_tickets_per_order;
    if (next < 0) return;
    if (step > 0 && totalQty() >= max) return Notify.info(`Mỗi đơn tối đa ${max} vé`);
    state.qty[id] = next;
    renderTypes();
    renderSummary();
  });
  $("toCheckout").addEventListener("click", (e) => {
    e.preventDefault();
    if (!state.museum) return;
    if (!state.date) return Notify.error("Vui lòng chọn ngày tham quan");
    if (!state.slot) return Notify.error("Vui lòng chọn khung giờ vào cổng");
    if (!totalQty()) return Notify.error("Vui lòng chọn ít nhất 1 vé");
    const remaining = remainingOf(state.slots.find((c) => c.slot === state.slot));
    if (totalQty() > remaining) return Notify.error(`Khung giờ ${state.slot} chỉ còn ${remaining} chỗ`);
    const ls = lines();
    BookingService.saveDraft({
      museum_id: state.museum.id,
      museum_name: state.museum.name,
      address: state.museum.address,
      visit_date: state.date,
      time_slot: state.slot,
      lines: ls,
      total: ls.reduce((s, l) => s + l.price * l.qty, 0),
    });
    location.href = Helpers.routeUrl("CHECKOUT");
  });

  /* ---------- Khởi tạo ---------- */
  (async function init() {
    try {
      const id = Helpers.query("museum_id") || BookingService.draft()?.museum_id || 1;
      const [museum, types, opt] = await Promise.all([MuseumService.get(id), BookingService.types(id), BookingService.options()]);
      Object.assign(state, { museum, types, opt });
      document.title = `Chọn vé - ${museum.name} | Bảo Tàng Di Sản`;
      $("tsMuseumName").textContent = museum.name;
      $("tsCode").textContent = `Mã địa điểm: BT-${String(museum.id).padStart(2, "0")}`;
      $("sumMuseum").textContent = museum.name;
      $("sumAddress").textContent = museum.address || "";
      $("maxTickets").textContent = opt.max_tickets_per_order;
      $("backLink").href = Helpers.routeUrl("MUSEUM_DETAIL", { id: museum.id });
      const closedDays = [0, 1, 2, 3, 4, 5, 6].filter((d) => Array.isArray(museum.open_days) && !museum.open_days.includes(d)).map((d) => WEEKDAYS[d]);
      $("closedNote").textContent = closedDays.length
        ? `Lưu ý: Bảo tàng đóng cửa vào ${closedDays.join(", ")} hàng tuần`
        : `Bảo tàng mở cửa tất cả các ngày trong tuần, ${museum.open_time || ""} - ${museum.close_time || ""}`;

      // Quay lại từ bước thanh toán: khôi phục lựa chọn cũ
      const d = BookingService.draft();
      const same = d && String(d.museum_id) === String(museum.id);
      if (same) d.lines.forEach((l) => (state.qty[l.ticket_type_id] = l.qty));
      // Đến từ ô đặt vé nhanh ở trang chủ: ?museum_id=&date=&type_id=
      const qDate = Helpers.query("date");
      const qType = Helpers.query("type_id");
      if (!same && qType && types.some((t) => String(t.id) === qType)) state.qty[qType] = 1;
      const now = new Date();
      state.month = new Date(now.getFullYear(), now.getMonth(), 1);
      renderTypes();
      renderCalendar();
      renderSlots();
      renderSummary();
      const maxIso = Format.isoDate(new Date(Date.now() + (opt.booking_days_ahead || 60) * 86400000));
      const openOn = (iso) => !Array.isArray(museum.open_days) || museum.open_days.includes(new Date(iso + "T00:00:00").getDay());
      if (!same && qDate && qDate >= todayIso && qDate <= maxIso && openOn(qDate)) {
        state.month = new Date(Number(qDate.slice(0, 4)), Number(qDate.slice(5, 7)) - 1, 1);
        renderCalendar();
        await chooseDate(qDate);
      } else if (same && d.visit_date >= todayIso) {
        state.month = new Date(Number(d.visit_date.slice(0, 4)), Number(d.visit_date.slice(5, 7)) - 1, 1);
        await chooseDate(d.visit_date);
        if (state.slots.some((c) => c.slot === d.time_slot)) {
          state.slot = d.time_slot;
          renderSlots();
          renderSummary();
        }
      }
    } catch (e) {
      $("tsMuseumName").textContent = "Không tải được thông tin bảo tàng";
      Notify.error(e.message);
    }
  })();
})();
