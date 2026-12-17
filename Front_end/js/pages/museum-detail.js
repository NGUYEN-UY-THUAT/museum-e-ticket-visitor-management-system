/* museum-detail.js — Chi tiết bảo tàng (pages/museum-detail.html?id=)
   Dữ liệu thật: bảo tàng, bảng giá vé, sự kiện của bảo tàng, chỗ trống từng khung giờ.
   Thẻ đặt vé nhanh bên phải lưu đơn (BookingService.saveDraft) rồi chuyển thẳng sang bước thanh toán. */

PublicNavbar.render();
SiteFooter.render();

/** Chuyển tab (gọi từ onclick trong HTML) */
function switchMuseumTab(tabKey, activeBtn) {
  document.querySelectorAll(".museum-tab-pane").forEach((p) => p.classList.add("hidden"));
  document.getElementById("tab-" + tabKey)?.classList.remove("hidden");
  document.querySelectorAll(".museum-tab-btn").forEach((b) => {
    b.classList.remove("bg-primary", "text-on-primary", "shadow-sm");
    b.classList.add("bg-surface-container-low", "text-on-surface-variant");
  });
  if (activeBtn) {
    activeBtn.classList.remove("bg-surface-container-low", "text-on-surface-variant");
    activeBtn.classList.add("bg-primary", "text-on-primary", "shadow-sm");
  }
}

(async function () {
  const $ = (id) => document.getElementById(id);
  const money = (v) => Format.number(v) + " đ";
  const WEEKDAYS = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  const hide = (id) => $(id)?.classList.add("hidden");
  document.querySelectorAll(".museum-tab-pane").forEach((p, i) => i && p.classList.add("hidden"));

  // Phần chỉ là ảnh / nội dung minh họa của thiết kế mẫu (chưa có trong CSDL) thì ẩn đi
  ["mdThumbs", "mdStats", "mdTreasures", "mdAudio", "mdBreakdown", "mdFeedback", "mdTransport"].forEach(hide);
  $("mdHeroCol").style.gridColumn = "1 / -1";

  const id = Helpers.query("id") || Helpers.query("museum_id") || 1;
  let museum, types, events;
  try {
    [museum, types, events] = await Promise.all([
      MuseumService.get(id),
      BookingService.types(id),
      EventService.list().catch(() => []),
    ]);
  } catch (e) {
    $("mdName").textContent = "Không tìm thấy bảo tàng";
    return Notify.error(e.message);
  }

  /* ---------- Thông tin chung ---------- */
  document.title = `${museum.name} | Bảo Tàng Di Sản`;
  const closed = [0, 1, 2, 3, 4, 5, 6].filter((d) => Array.isArray(museum.open_days) && !museum.open_days.includes(d)).map((d) => WEEKDAYS[d]);
  const daysText = closed.length ? `(Đóng cửa ${closed.join(", ")})` : "(Mở cửa tất cả các ngày)";
  const hours = `${museum.open_time || ""} - ${museum.close_time || ""}`;
  $("mdCrumb").textContent = museum.name;
  $("mdName").textContent = museum.name;
  $("mdBadge").textContent = museum.badge_label || "Bảo tàng";
  $("mdCode").textContent = `Mã bảo tàng: BT-${String(museum.id).padStart(2, "0")}`;
  $("mdRating").textContent = Number(museum.rating || 0).toFixed(1);
  $("mdReviews").textContent = `(${Format.number(museum.review_count || 0)} lượt đánh giá)`;
  $("mdAddress").textContent = museum.address || "";
  $("mdHours").textContent = hours;
  $("mdDays").textContent = daysText;
  if (museum.image_url) $("mdHero").style.backgroundImage = `url("${encodeURI(museum.image_url)}")`;
  $("mdHero").setAttribute("aria-label", museum.name);
  $("mdHeroTag").textContent = museum.badge_label || "Bảo tàng";
  $("mdHeroTitle").textContent = museum.name;
  $("mdHeroSub").textContent = museum.address || "";
  $("mdIntroSub").textContent = `Mở cửa ${hours} ${daysText}`;
  $("mdDesc").innerHTML = `<p>${Format.escape(museum.description || "Thông tin giới thiệu đang được cập nhật.")}</p>`;
  $("mdTabReviews").textContent = `Đánh giá (${Format.number(museum.review_count || 0)})`;
  $("mdScore").textContent = Number(museum.rating || 0).toFixed(1);
  $("mdScoreNote").textContent = `Dựa trên ${Format.number(museum.review_count || 0)} lượt đánh giá của khách tham quan`;
  $("mdMap").dataset.location = `${museum.name}, ${museum.address || ""}`;
  $("mdMapAddr").textContent = museum.address || "";
  $("mdMapHours").textContent = `Giờ mở cửa: ${hours} ${daysText}`;
  $("mdMapLink").href = museum.latitude ? `https://www.google.com/maps/search/?api=1&query=${museum.latitude},${museum.longitude}` : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(museum.name + " " + (museum.address || ""))}`;
  $("mdMinPrice").textContent = money(Math.min(...types.map((t) => Number(t.price)).filter((p) => p > 0), museum.min_price || Infinity) || 0);
  $("mdSave").addEventListener("click", () => Notify.success("Đã lưu bảo tàng vào danh sách yêu thích"));
  $("mdShare").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(location.href);
      Notify.success("Đã sao chép đường dẫn bảo tàng");
    } catch {
      Notify.info(location.href);
    }
  });

  /* ---------- Bảng giá vé ---------- */
  $("mdPrices").innerHTML =
    types
      .map(
        (t) => `<div class="flex items-center justify-between p-4 rounded-xl bg-surface-container-low hover:bg-surface-container transition-colors">
      <div class="space-y-0.5"><div class="flex items-center gap-2"><span class="font-title-md text-title-md text-primary font-semibold">${Format.escape(t.name)}</span></div>
      <p class="font-body-sm text-body-sm text-on-surface-variant">${Format.escape(t.description || "")}</p></div>
      <div class="text-right"><span class="font-headline-sm text-headline-sm text-primary font-bold">${Number(t.price) ? money(t.price) : "MIỄN PHÍ"}</span>
      <span class="block font-label-sm text-label-sm text-on-surface-variant">/ người / lượt</span></div></div>`,
      )
      .join("") || `<p class="font-body-sm text-body-sm text-on-surface-variant">Bảo tàng chưa mở bán vé trực tuyến.</p>`;

  /* ---------- Sự kiện của bảo tàng ---------- */
  const box = $("mdEvents");
  const tpl = box.querySelector("[data-tpl]");
  box.innerHTML = "";
  const mine = events.filter((e) => String(e.museum_id ?? 1) === String(museum.id) && e.status !== "finished" && e.status !== "cancelled").slice(0, 4);
  mine.forEach((ev) => {
    const el = tpl.cloneNode(true);
    const badges = el.querySelectorAll(".absolute");
    badges[0].textContent = ev.status === "ongoing" ? "Đang diễn ra" : "Sắp diễn ra";
    badges[1].textContent = Format.dateTime(ev.start_time);
    el.querySelector("[role=img]").setAttribute("aria-label", ev.title);
    el.querySelector("h4").textContent = ev.title;
    el.querySelector("p").textContent = ev.description || "";
    const foot = el.querySelectorAll(".border-t > span");
    foot[0].innerHTML = `<span class="material-symbols-outlined text-[16px] text-secondary">location_on</span> ${Format.escape(ev.location || "")}`;
    foot[1].textContent = ev.remaining > 0 ? `Còn ${ev.remaining} chỗ` : "Hết chỗ";
    el.style.cursor = "pointer";
    el.addEventListener("click", () => (location.href = Helpers.routeUrl("EVENT_DETAIL", { id: ev.id })));
    box.appendChild(el);
  });
  if (!mine.length) box.innerHTML = `<p class="font-body-sm text-body-sm text-on-surface-variant">Hiện chưa có sự kiện sắp diễn ra tại bảo tàng này.</p>`;

  /* ---------- Thẻ đặt vé nhanh ---------- */
  const qty = {};
  let slots = [];
  let slot = null;
  const opt = await BookingService.options();
  const today = Format.isoDate();
  const last = new Date();
  last.setDate(last.getDate() + opt.booking_days_ahead);
  $("mdDate").min = today;
  $("mdDate").max = Format.isoDate(last);

  const isOpen = (iso) => !Array.isArray(museum.open_days) || museum.open_days.includes(new Date(iso + "T00:00").getDay());
  const total = () => types.reduce((s, t) => s + (qty[t.id] || 0) * Number(t.price), 0);
  const count = () => Object.values(qty).reduce((s, n) => s + n, 0);

  function renderTypes() {
    $("mdTypes").innerHTML = types
      .map(
        (t) => `<div class="flex items-center justify-between p-3 rounded-xl bg-surface-container-low">
        <div><span class="font-label-lg text-label-lg font-semibold text-primary block">${Format.escape(t.name)}</span><span class="font-label-sm text-label-sm text-on-surface-variant">${money(t.price)}</span></div>
        <div class="flex items-center gap-3">
          <button class="w-8 h-8 rounded-lg bg-surface-container-lowest text-primary flex items-center justify-center font-bold text-lg hover:bg-surface-container" data-type="${t.id}" data-step="-1" type="button">-</button>
          <span class="font-title-md text-title-md font-semibold text-primary w-5 text-center">${qty[t.id] || 0}</span>
          <button class="w-8 h-8 rounded-lg bg-surface-container-lowest text-primary flex items-center justify-center font-bold text-lg hover:bg-surface-container" data-type="${t.id}" data-step="1" type="button">+</button>
        </div></div>`,
      )
      .join("");
    $("total-price").textContent = money(total());
  }

  function renderSlots() {
    $("mdSlots").innerHTML =
      slots
        .map((c) => {
          const left = c.remaining ?? c.capacity - c.booked;
          const off = c.locked || c.closed || left <= 0;
          return `<label class="cursor-pointer${off ? " opacity-60" : ""}"><input ${c.slot === slot ? "checked" : ""} ${off ? "disabled" : ""} class="peer sr-only" name="time_slot" type="radio" value="${c.slot}">
          <div class="p-2.5 rounded-xl bg-surface-container-low peer-checked:bg-primary-container peer-checked:text-on-primary text-center transition-all">
          <span class="block font-label-md text-label-md font-semibold">${c.slot}</span><span class="text-[11px] opacity-80">${off ? "Hết chỗ" : `Còn ${left} chỗ`}</span></div></label>`;
        })
        .join("") || `<span class="font-label-sm text-label-sm text-on-surface-variant">Không có khung giờ</span>`;
  }

  $("mdDate").addEventListener("change", async () => {
    const d = $("mdDate").value;
    slot = null;
    if (!d) return;
    if (!isOpen(d)) {
      slots = [];
      $("mdSlots").innerHTML = `<span class="font-label-sm text-label-sm text-error">Bảo tàng đóng cửa ngày này</span>`;
      return;
    }
    try {
      slots = await BookingService.slots(museum, d);
      renderSlots();
    } catch (e) {
      Notify.error(e.message);
    }
  });
  $("mdSlots").addEventListener("change", (e) => (slot = e.target.value));
  $("mdTypes").addEventListener("click", (e) => {
    const b = e.target.closest("[data-type]");
    if (!b) return;
    const step = Number(b.dataset.step);
    const n = (qty[b.dataset.type] || 0) + step;
    if (n < 0) return;
    if (step > 0 && count() >= opt.max_tickets_per_order) return Notify.info(`Mỗi đơn tối đa ${opt.max_tickets_per_order} vé`);
    qty[b.dataset.type] = n;
    renderTypes();
  });
  $("mdBook").href = Helpers.routeUrl("BOOKING", { museum_id: museum.id });
  $("mdBook").addEventListener("click", (e) => {
    // Chưa chọn đủ ở thẻ nhanh thì sang trang chọn vé đầy đủ
    if (!$("mdDate").value || !slot || !count()) return;
    e.preventDefault();
    const c = slots.find((x) => x.slot === slot);
    if (c && count() > (c.remaining ?? c.capacity - c.booked)) return Notify.error(`Khung giờ ${slot} không đủ chỗ`);
    const lines = types.filter((t) => qty[t.id] > 0).map((t) => ({ ticket_type_id: t.id, name: t.name, price: Number(t.price), qty: qty[t.id] }));
    BookingService.saveDraft({ museum_id: museum.id, museum_name: museum.name, address: museum.address, visit_date: $("mdDate").value, time_slot: slot, lines, total: total() });
    location.href = Helpers.routeUrl("CHECKOUT");
  });
  renderTypes();
})();
