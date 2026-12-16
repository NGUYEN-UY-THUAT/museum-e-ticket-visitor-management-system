/* event-detail.js — Chi tiết + đăng ký sự kiện (pages/event-detail.html?id=...)
   USE_MOCK = false: GET /events/<id>, POST /event-registrations (backend kiểm tra còn chỗ, gửi email mã đăng ký).
   USE_MOCK = true : EventService dùng dữ liệu mẫu trong localStorage. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  const $ = (id) => document.getElementById(id);
  const WEEKDAYS = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  const MAX_PER_REG = 10; // khớp RegistrationSerializer.attendees max_value ở backend
  const time = (v) => String(v || "").slice(11, 16);
  const day = (v) => String(v || "").slice(0, 10);

  const id = Helpers.query("id");
  if (!id) {
    location.href = Helpers.routeUrl("EVENTS");
    return;
  }

  let ev;
  try {
    ev = await EventService.get(id);
  } catch (e) {
    $("edTitle").textContent = "Không tìm thấy sự kiện";
    $("edLead").textContent = e.message || "";
    $("bookingCard").classList.add("hidden");
    return;
  }
  const museum = await MuseumService.get(ev.museum_id || 1).catch(() => ({}));
  const remaining = () => (ev.remaining != null ? Number(ev.remaining) : Math.max(0, Number(ev.capacity) - Number(ev.registered)));
  const registered = () => Number(ev.capacity) - remaining();

  /* ---------- Thông tin sự kiện ---------- */
  function fillInfo() {
    const left = remaining();
    const d = new Date(day(ev.start_time) + "T00:00:00");
    const sameDay = day(ev.start_time) === day(ev.end_time);
    const minutes = sameDay ? Helpers.timeToMinutes(time(ev.end_time)) - Helpers.timeToMinutes(time(ev.start_time)) : 0;

    document.title = `${ev.title} | Bảo Tàng Di Sản`;
    $("edCrumb").textContent = ev.title;
    $("edCode").textContent = "Mã SK: #" + ev.id;
    $("edTitle").textContent = ev.title;
    $("edLead").textContent = ev.description || "";
    $("edDesc").textContent = ev.description || "Thông tin chi tiết sẽ được cập nhật.";
    $("edMuseumTag").textContent = museum.name || "";
    $("edDate").textContent = `${WEEKDAYS[d.getDay()]}, ${Format.date(day(ev.start_time))}`;
    $("edTime").textContent = sameDay
      ? `${time(ev.start_time)} - ${time(ev.end_time)}${minutes > 0 ? ` (${minutes} phút)` : ""}`
      : `${time(ev.start_time)} ${Format.date(day(ev.start_time))} → ${time(ev.end_time)} ${Format.date(day(ev.end_time))}`;
    $("edMuseum").textContent = museum.name || "Bảo tàng";
    $("edLocation").textContent = ev.location || "";
    $("edCapacity").textContent = `${ev.capacity} chỗ`;
    $("edRegistered").textContent = `Đã đăng ký ${registered()} · Còn ${left} chỗ`;

    let badge = left > 0 ? `Còn ${left} chỗ` : "Đã hết chỗ";
    if (ev.status === "finished") badge = "Đã kết thúc";
    else if (ev.status === "cancelled") badge = "Đã hủy";
    else if (ev.status === "ongoing") badge = "Đang diễn ra";
    $("edBadge").textContent = badge;
    $("edLeft").textContent = ev.status === "upcoming" ? (left > 0 ? `Còn ${left} chỗ` : "Hết chỗ") : badge;
    $("edMax").textContent = `Tối đa ${Math.min(MAX_PER_REG, Math.max(1, left))} người / lần đăng ký`;

    if (museum.image_url) {
      $("edHero").style.backgroundImage = `url("${museum.image_url}")`;
      $("edMapPhoto").style.backgroundImage = `url("${museum.image_url}")`;
    }
    $("edMapTitle").textContent = "Chỉ đường tới " + (museum.name || "bảo tàng");
    $("edMapAddr").textContent = museum.address || "";
    $("edMapName").textContent = [museum.name, ev.location].filter(Boolean).join(" · ");
  }

  /* ---------- Trạng thái thẻ đăng ký ---------- */
  function showCard(which) {
    ["bookingCard", "soldOutCard", "successCard"].forEach((c) => $(c).classList.toggle("hidden", c !== which));
  }
  function decideCard() {
    if (ev.status === "upcoming" && remaining() > 0) return showCard("bookingCard");
    $("edFullTitle").textContent = ev.status === "upcoming" ? "Sự kiện đã hết chỗ" : ev.status === "finished" ? "Sự kiện đã kết thúc" : "Sự kiện không nhận đăng ký";
    $("edFullText").textContent =
      ev.status === "upcoming" ? `Sự kiện đã đủ ${ev.capacity} người tham dự.` : "Sự kiện này hiện không còn nhận đăng ký. Mời bạn xem các sự kiện khác.";
    showCard("soldOutCard");
  }

  /* ---------- Số người ---------- */
  let count = 1;
  const maxCount = () => Math.max(1, Math.min(MAX_PER_REG, remaining()));
  function setCount(n) {
    count = Math.min(maxCount(), Math.max(1, n));
    $("ticketCountDisplay").textContent = count;
    $("summaryCount").textContent = count;
    $("btnDecrement").disabled = count <= 1;
    $("btnIncrement").disabled = count >= maxCount();
  }
  $("btnDecrement").addEventListener("click", () => setCount(count - 1));
  $("btnIncrement").addEventListener("click", () => setCount(count + 1));

  /* ---------- Điền sẵn thông tin khách đã đăng nhập ---------- */
  const me = CustomerService.current();
  if (me) {
    $("fullName").value = me.full_name || "";
    $("phoneNumber").value = me.phone || "";
    $("emailAddress").value = me.email || "";
  }

  /* ---------- Gửi đăng ký ---------- */
  $("regForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = {
      full_name: $("fullName").value.trim(),
      phone: $("phoneNumber").value.replace(/\s/g, ""),
      email: $("emailAddress").value.trim().toLowerCase(),
      attendees: count,
    };
    const errors = Validation.validate(data, {
      full_name: [[Validation.required, "Vui lòng nhập họ tên"]],
      phone: [[Validation.phone, "Số điện thoại không hợp lệ"]],
      email: [[Validation.email, "Email không hợp lệ"]],
    });
    const first = Object.values(errors)[0];
    if (first) return Notify.error(first);

    const btn = $("edSubmit");
    btn.disabled = true;
    $("edSubmitText").textContent = "Đang gửi đăng ký...";
    try {
      const reg = await EventService.register(ev.id, data);
      ev = await EventService.get(ev.id).catch(() => ({ ...ev, registered: Number(ev.registered) + count, remaining: remaining() - count }));
      fillInfo();
      showSuccess(reg, data);
    } catch (err) {
      Notify.error(err.message || "Đăng ký không thành công");
    } finally {
      btn.disabled = false;
      $("edSubmitText").textContent = "Xác nhận đăng ký";
    }
  });

  function showSuccess(reg, data) {
    $("successEmailDisplay").textContent = data.email;
    $("edRegCode").textContent = reg.code;
    $("edRegCode2").textContent = reg.code;
    $("ticketOwner").textContent = data.full_name;
    $("ticketCountBadge").textContent = `${data.attendees} người`;
    $("edRegTime").textContent = `${time(ev.start_time)}, ${Format.date(day(ev.start_time))}`;
    $("edRegPlace").textContent = ev.location || museum.name || "";
    const qr = $("edRegQr");
    if (!API_CONFIG.USE_MOCK) {
      const src = `${API_CONFIG.BASE_URL}${API_CONFIG.ENDPOINTS.REGISTRATIONS}/${encodeURIComponent(reg.code)}/qr`;
      qr.innerHTML = `<img src="${Format.escape(src)}" alt="Mã QR đăng ký ${Format.escape(reg.code)}" width="140" height="140" style="width:140px;height:140px;object-fit:contain" />`;
    } else Helpers.renderQR(qr, reg.code, 140);
    // Google Calendar: thời gian theo giờ Việt Nam
    const g = (v) => String(v).replace(/[-:]/g, "").slice(0, 13) + "00";
    $("edCalendar").href =
      "https://calendar.google.com/calendar/render?action=TEMPLATE" +
      `&text=${encodeURIComponent(ev.title)}&dates=${g(ev.start_time)}/${g(ev.end_time || ev.start_time)}&ctz=Asia/Ho_Chi_Minh` +
      `&details=${encodeURIComponent("Mã đăng ký: " + reg.code)}&location=${encodeURIComponent([ev.location, museum.name, museum.address].filter(Boolean).join(", "))}`;
    showCard("successCard");
    Notify.success("Đăng ký thành công! Mã đăng ký: " + reg.code);
  }

  $("edReset").addEventListener("click", () => {
    $("regForm").reset();
    if (me) {
      $("fullName").value = me.full_name || "";
      $("phoneNumber").value = me.phone || "";
    }
    setCount(1);
    decideCard();
  });

  /* ---------- Chia sẻ ---------- */
  $("btnShare")?.addEventListener("click", async () => {
    const url = location.href;
    try {
      if (navigator.share) await navigator.share({ title: ev.title, url });
      else {
        await navigator.clipboard.writeText(url);
        Notify.success("Đã sao chép liên kết sự kiện");
      }
    } catch {
      /* người dùng hủy chia sẻ */
    }
  });

  fillInfo();
  setCount(1);
  decideCard();
})();
