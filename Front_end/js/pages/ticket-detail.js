/* ticket-detail.js — Chi tiết 1 vé + mã QR (pages/ticket-detail.html?code=TK...)
   Lấy vé theo mã: USE_MOCK = false gọi GET /tickets/code/<mã> (kèm type_name, museum_name, qr_url);
   USE_MOCK = true đọc vé mẫu trong localStorage. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  const $ = (id) => document.getElementById(id);
  const money = (v) => (Number(v) ? Format.number(v) + " đ" : "Miễn phí");
  const WEEKDAYS = ["Chủ Nhật", "Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy"];
  const METHODS = { vnpay: "Qua VNPAY-QR", momo: "Qua ví MoMo", card: "Qua thẻ ngân hàng", online: "Thanh toán trực tuyến", counter: "Thanh toán tại quầy" };
  const STATUS = {
    paid: ["Hợp lệ · Sẵn sàng", "Đã thanh toán"],
    pending: ["Chờ thanh toán", "Chưa thanh toán"],
    used: ["Đã sử dụng", "Đã thanh toán"],
    cancelled: ["Đã hủy", "Đã hủy"],
    refunded: ["Đã hoàn tiền", "Đã hoàn tiền"],
    expired: ["Hết hạn", "Hết hạn"],
  };

  const code = (Helpers.query("code") || "").trim().toUpperCase();
  if (!code) {
    location.href = Helpers.routeUrl(CustomerService.isLoggedIn() ? "MY_TICKETS" : "TICKET_LOOKUP");
    return;
  }

  let t;
  try {
    t = await BookingService.ticket(code);
  } catch (e) {
    $("tdStatus").textContent = "Không tìm thấy vé";
    $("tdMuseum").textContent = e.message || "Không tìm thấy vé " + code;
    $("tdCode").textContent = code;
    $("tdQr").innerHTML = "";
    return;
  }
  const museum = await MuseumService.get(t.museum_id || 1).catch(() => ({}));
  const today = Format.isoDate();
  const status = t.status === "paid" && t.visit_date < today ? "expired" : t.status;

  document.title = `Vé ${t.code} | Bảo Tàng Di Sản`;
  $("tdCrumb").textContent = "Chi tiết vé " + t.code;
  $("tdStatus").textContent = STATUS[status]?.[0] || status;
  $("tdMuseum").textContent = t.museum_name || museum.name || "Vé tham quan";
  $("tdAddress").textContent = museum.address || "";
  $("tdCode").textContent = t.code;
  $("tdDate").textContent = Format.date(t.visit_date);
  $("tdWeekday").textContent = WEEKDAYS[new Date(t.visit_date + "T00:00:00").getDay()];
  $("tdSlot").textContent = t.time_slot || "Cả ngày";
  $("tdName").textContent = t.customer_name || "";
  $("tdPhone").textContent = t.phone || "—";
  $("tdEmail").textContent = t.email || "—";

  /* Chi tiết vé & tiền */
  const qty = Number(t.quantity) || 1;
  $("tdCount").textContent = `Chi tiết ${qty} lượt vé`;
  $("tdPay").textContent = STATUS[status]?.[1] || "";
  $("tdLines").innerHTML = `
    <div class="flex justify-between items-center text-on-surface">
      <span>${qty}× ${Format.escape(t.type_name || "Vé tham quan")}</span>
      <span class="font-semibold text-right">${money(Math.round(Number(t.total) / qty))} / vé</span>
    </div>`;
  $("tdTotalLabel").textContent = t.status === "pending" ? "Cần thanh toán tại quầy" : "Tổng cộng thanh toán";
  $("tdMethod").textContent = t.status === "pending" ? "Thanh toán trước giờ tham quan" : METHODS[t.payment_method] || METHODS.online;
  $("tdTotal").textContent = money(t.total);

  /* Mã QR */
  $("ticket-serial").textContent = t.code;
  $("tdCopy").addEventListener("click", () => {
    navigator.clipboard?.writeText(t.code);
    Notify.info("Đã sao chép mã vé " + t.code);
  });
  if (status === "pending") {
    $("tdQrTag").textContent = "CHƯA KÍCH HOẠT";
    $("tdQr").innerHTML = '<p class="font-body-sm text-body-sm text-on-surface-variant p-4">Mã QR được kích hoạt sau khi bạn thanh toán tại quầy vé.</p>';
  } else {
    BookingService.renderQr($("tdQr"), t, 200);
  }
  if (status !== "paid" && status !== "pending") {
    $("qr-matrix-wrapper").classList.add("opacity-30", "grayscale");
    $("qr-zone").classList.add("bg-surface-dim/40");
    $("tdQrTag").textContent = (STATUS[status]?.[0] || status).toUpperCase();
    $("tdQrNote").textContent = "Vé này không còn dùng để vào cổng";
  }
  if (status === "used") {
    $("used-stamp").classList.remove("hidden");
    $("tdUsedAt").textContent = t.used_at ? Format.dateTime(t.used_at) : Format.date(t.visit_date);
  }

  /* Bản đồ & ảnh bảo tàng */
  const addr = museum.address || t.museum_name || "";
  const city = (addr.split(",").pop() || "").trim();
  $("tdCity").textContent = city;
  $("tdCity").classList.toggle("hidden", !city);
  $("tdMapAddr").textContent = addr;
  $("tdMapLink").href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(`${t.museum_name || museum.name || ""} ${addr}`.trim());
  if (museum.image_url) $("tdPhoto").style.backgroundImage = `url("${museum.image_url}")`;

  /* Đánh giá (vé đã dùng) và đổi / hủy (vé còn hiệu lực) */
  $("tdReview").addEventListener("click", () => (location.href = Helpers.routeUrl("SURVEY", { code: t.code })));
  $("tdChange").href = Helpers.routeUrl("TICKET_CHANGE", { code: t.code });
  if (status !== "paid" && status !== "pending") $("tdChange").classList.add("hidden");
  $("tdMine").href = CustomerService.isLoggedIn() ? Helpers.routeUrl("MY_TICKETS") : Helpers.routeUrl("ACCOUNT_LOGIN", { next: "my-tickets.html" });
})();
