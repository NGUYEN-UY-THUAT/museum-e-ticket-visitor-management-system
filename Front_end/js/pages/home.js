/* home.js — Trang chủ (index.html)
   Ô đặt vé nhanh, 3 bảo tàng nổi bật và 3 sự kiện sắp diễn ra lấy từ backend (USE_MOCK = false) hoặc dữ liệu mẫu. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => Format.escape(s ?? "");
  const WEEKDAYS = ["CN", "T2", "T3", "T4", "T5", "T6", "T7"];
  const money = (v) => (Number(v) ? Format.number(v) + "đ" : "Miễn phí");
  const fill = (el, k, v) => {
    const x = el.querySelector(`[data-f="${k}"]`);
    if (x) x.textContent = v ?? "";
    return x;
  };
  const days = (m) => {
    const d = Array.isArray(m.open_days) ? m.open_days : [];
    if (d.length === 7) return "Hàng ngày";
    const closed = [0, 1, 2, 3, 4, 5, 6].filter((x) => !d.includes(x)).map((x) => WEEKDAYS[x]);
    return closed.length ? "Nghỉ " + closed.join(", ") : "";
  };

  /* ---------- Bảo tàng ---------- */
  let museums = [];
  try {
    const res = await MuseumService.list({ sort: "popular", pageSize: 50 });
    museums = res.items || res;
    if (res.total) $("hmAll").textContent = `Xem tất cả ${res.total} bảo tàng thành viên`;
  } catch {
    /* giữ nội dung mẫu nếu không gọi được API */
  }

  document.querySelectorAll("[data-museum-card]").forEach((card, i) => {
    const m = museums[i];
    if (!m) return card.classList.add("hidden");
    if (m.image_url) fill(card, "img").style.backgroundImage = `url("${m.image_url}")`;
    fill(card, "rating", `${m.rating ?? "–"} (${Format.number(m.review_count || 0)})`);
    fill(card, "city", (m.address || "").split(",").slice(-2).join(",").trim());
    fill(card, "hours", `${m.open_time || ""} - ${m.close_time || ""} ${days(m) ? "(" + days(m) + ")" : ""}`.trim());
    fill(card, "name", m.name);
    fill(card, "desc", m.description || "");
    fill(card, "price", money(m.min_price));
    card.querySelector('[data-f="detail"]').href = Helpers.routeUrl("MUSEUM_DETAIL", { id: m.id });
    card.querySelector('[data-f="book"]').href = Helpers.routeUrl("BOOKING", { museum_id: m.id });
  });

  /* ---------- Ô đặt vé nhanh ---------- */
  const sel = $("hbMuseum");
  sel.innerHTML = museums.length
    ? [...museums].sort((a, b) => a.id - b.id).map((m) => `<option value="${m.id}">${esc(m.name)}</option>`).join("")
    : '<option value="1">Bảo tàng Lịch sử Quốc gia</option>';
  const date = $("hbDate");
  date.min = Format.isoDate();
  date.max = Format.isoDate(new Date(Date.now() + 60 * 86400000));
  date.value = Format.isoDate(new Date(Date.now() + 86400000));

  async function loadTypes() {
    try {
      const types = await BookingService.types(sel.value);
      $("hbType").innerHTML = types.map((t) => `<option value="${t.id}">1 ${esc(t.name)} (${money(t.price)})</option>`).join("");
    } catch {
      $("hbType").innerHTML = "";
    }
  }
  function updateLink() {
    const params = { museum_id: sel.value };
    if (date.value) params.date = date.value;
    if ($("hbType").value) params.type_id = $("hbType").value;
    $("hbGo").href = Helpers.routeUrl("BOOKING", params);
  }
  sel.addEventListener("change", async () => {
    await loadTypes();
    updateLink();
  });
  date.addEventListener("change", updateLink);
  $("hbType").addEventListener("change", updateLink);
  $("hbForm").addEventListener("submit", (e) => {
    e.preventDefault();
    location.href = $("hbGo").href;
  });
  await loadTypes();
  updateLink();

  /* ---------- Sự kiện sắp diễn ra ---------- */
  let events = [];
  try {
    events = (await EventService.list())
      .filter((e) => e.status === "upcoming" || e.status === "ongoing")
      .sort((a, b) => String(a.start_time).localeCompare(String(b.start_time)));
  } catch {
    /* bỏ qua */
  }
  const byId = Object.fromEntries(museums.map((m) => [String(m.id), m]));
  document.querySelectorAll("[data-event-card]").forEach((card, i) => {
    const e = events[i];
    if (!e) return card.classList.add("hidden");
    const m = byId[String(e.museum_id || 1)] || {};
    const left = e.remaining != null ? Number(e.remaining) : Math.max(0, Number(e.capacity) - Number(e.registered));
    if (m.image_url) fill(card, "img").style.backgroundImage = `url("${m.image_url}")`;
    fill(card, "badge", left <= 0 ? "Đã hết chỗ" : left <= 10 ? `Sắp hết chỗ (${left} chỗ)` : `Còn ${left} chỗ`);
    fill(card, "when", `${Format.date(String(e.start_time).slice(0, 10))} • ${String(e.start_time).slice(11, 16)} - ${String(e.end_time || "").slice(11, 16)}`);
    fill(card, "title", e.title);
    fill(card, "desc", e.description || "");
    fill(card, "place", [e.location, m.name].filter(Boolean).join(" - "));
    card.querySelector('[data-f="link"]').href = Helpers.routeUrl("EVENT_DETAIL", { id: e.id });
  });
})();
