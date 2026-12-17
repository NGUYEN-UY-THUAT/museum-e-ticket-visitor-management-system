/* checkout.js — Bước 2 đặt vé: thông tin người đặt + thanh toán (pages/checkout.html)
   Đọc đơn đang chọn từ BookingService.draft(), tạo vé (POST /tickets) rồi thanh toán giả lập, chuyển sang trang kết quả. */

PublicNavbar.render();
SiteFooter.render();

(function () {
  const $ = (id) => document.getElementById(id);
  const WEEKDAYS = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  const money = (v) => Format.number(v);
  const draft = BookingService.draft();

  if (!draft || !draft.lines?.length) {
    Notify.info("Bạn chưa chọn vé, vui lòng chọn ngày và loại vé trước");
    setTimeout(() => (location.href = Helpers.routeUrl("BOOKING")), 900);
    return;
  }

  /* ---------- Tóm tắt đơn ---------- */
  const qty = draft.lines.reduce((s, l) => s + l.qty, 0);
  const day = new Date(draft.visit_date + "T00:00");
  const h = parseInt(draft.time_slot, 10);
  $("coMuseum").textContent = draft.museum_name;
  $("coAddress").textContent = draft.address || "";
  $("coTickets").textContent = `${qty} vé`;
  $("coDate").textContent = Format.date(day);
  $("coWeekday").textContent = WEEKDAYS[day.getDay()];
  $("coSlot").textContent = draft.time_slot;
  $("coSlotPart").textContent = h < 12 ? "Phiên tham quan sáng" : "Phiên tham quan chiều";
  $("coLines").innerHTML = draft.lines
    .map(
      (l) => `<div class="flex items-center justify-between font-body-sm text-body-sm"><div class="flex items-center gap-2">
        <span class="w-6 h-6 rounded bg-surface-container text-primary font-bold flex items-center justify-center text-xs">${l.qty}</span>
        <span class="text-on-surface">${Format.escape(l.name)}</span></div>
        <span class="font-label-lg text-label-lg text-primary tabular-nums">${money(l.price * l.qty)}đ</span></div>`,
    )
    .join("");
  $("coCount").textContent = `Tạm tính (${qty} vé)`;
  $("coSubtotal").textContent = money(draft.total) + "đ";
  $("coTotal").textContent = money(draft.total);
  $("coBtnText").textContent = draft.total > 0 ? `THANH TOÁN ${money(draft.total)}đ NGAY` : "XÁC NHẬN ĐẶT VÉ";

  /* ---------- Điền sẵn thông tin khách đã đăng nhập ---------- */
  const form = $("checkout-form");
  const me = CustomerService.current();
  if (me) Helpers.fillForm(form, { customer_name: me.full_name, email: me.email, phone: me.phone });

  /* ---------- Chọn phương thức thanh toán ---------- */
  const options = document.querySelectorAll("#payment-options label");
  const highlight = () =>
    options.forEach((c) => {
      const on = c.querySelector("input").checked;
      c.classList.toggle("ring-2", on);
      c.classList.toggle("ring-secondary/80", on);
    });
  options.forEach((c) => c.addEventListener("change", highlight));
  highlight();
  const method = () => document.querySelector('input[name="payment_method"]:checked')?.value || "vnpay";
  const toApiMethod = (m) => ({ vnpay: "vnpay", momo: "momo", napas: "card", international: "card", counter: "counter" })[m] || "online";
  document.querySelectorAll('input[name="payment_method"]').forEach((r) =>
    r.addEventListener("change", () => ($("coBtnText").textContent = method() === "counter" ? "GIỮ CHỖ - TRẢ TẠI QUẦY" : draft.total > 0 ? `THANH TOÁN ${money(draft.total)}đ NGAY` : "XÁC NHẬN ĐẶT VÉ")),
  );

  /* ---------- Đồng hồ giữ chỗ (nhắc khách hoàn tất sớm) ---------- */
  let left = 15 * 60;
  const timer = setInterval(() => {
    left--;
    $("countdown-timer").textContent = `${String(Math.floor(left / 60)).padStart(2, "0")}:${String(left % 60).padStart(2, "0")}`;
    if (left <= 0) {
      clearInterval(timer);
      Notify.info("Đã hết thời gian giữ chỗ, vui lòng kiểm tra lại khung giờ trước khi thanh toán");
    }
  }, 1000);

  /* ---------- Thanh toán ---------- */
  const btn = $("submit-payment-btn");
  btn.addEventListener("click", async () => {
    const data = Helpers.formData(form);
    const errors = Validation.validate(data, {
      customer_name: [[Validation.required, "Vui lòng nhập họ tên"]],
      phone: [[Validation.required, "Vui lòng nhập số điện thoại"], [Validation.phone, "Số điện thoại không hợp lệ"]],
      email: [[Validation.required, "Vui lòng nhập email"], [Validation.email, "Email không hợp lệ"]],
    });
    const first = Object.values(errors)[0];
    if (first) return Notify.error(first);
    if (!$("terms-check").checked) return Notify.error("Vui lòng đồng ý với điều khoản dịch vụ");

    btn.disabled = true;
    const label = $("coBtnText").textContent;
    $("coBtnText").textContent = "ĐANG XỬ LÝ...";
    try {
      const contact = { customer_name: data.customer_name.trim(), email: data.email.trim().toLowerCase(), phone: data.phone.replace(/\s/g, "") };
      const tickets = await BookingService.placeOrder(draft, contact, toApiMethod(method()));
      clearInterval(timer);
      location.href = Helpers.routeUrl("PAYMENT_RESULT", { codes: tickets.map((t) => t.code).join(",") });
    } catch (e) {
      Notify.error(e.message);
      btn.disabled = false;
      $("coBtnText").textContent = label;
    }
  });
})();
