/* payment-result.js — Bước 3: kết quả thanh toán + vé điện tử QR (pages/payment-result.html?codes=TK...,TK...)
   Lấy lại từng vé theo mã (GET /tickets/code/<mã>) để hiển thị đúng trạng thái đang lưu trên máy chủ. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  const $ = (id) => document.getElementById(id);
  const money = (v) => Format.number(v) + " đ";
  const METHODS = { vnpay: "Cổng VNPAY-QR", momo: "Ví MoMo", card: "Thẻ ngân hàng", online: "Thanh toán trực tuyến", counter: "Thanh toán tại quầy" };
  const show = (id) => {
    $(id).classList.remove("hidden");
    $(id).classList.add("flex");
  };

  const codes = (Helpers.query("codes") || BookingService.lastResult()?.codes?.join(",") || "").split(",").map((c) => c.trim()).filter(Boolean);

  function fail(message) {
    $("prFailText").textContent = message;
    $("prError").textContent = "Không lấy được thông tin vé";
    $("prFailOrder").textContent = codes.join(", ") || "—";
    show("state-failed");
  }

  if (!codes.length) return fail("Không tìm thấy đơn đặt vé nào. Vui lòng đặt vé lại hoặc tra cứu vé bằng email / số điện thoại.");

  let tickets;
  try {
    tickets = await Promise.all(codes.map((c) => BookingService.ticket(c)));
  } catch (e) {
    return fail(e.message);
  }

  const first = tickets[0];
  const pending = tickets.some((t) => t.status === "pending");
  const qty = tickets.reduce((s, t) => s + Number(t.quantity), 0);
  const museum = await MuseumService.get(first.museum_id || 1).catch(() => null);

  /* ---------- Phần đầu trang ---------- */
  if (pending) {
    $("prTitle").textContent = "Đặt chỗ thành công!";
    $("prBadge").textContent = "Đã giữ chỗ · Thanh toán tại quầy";
    $("prSubtitle").textContent = "Vui lòng thanh toán tại quầy vé trước giờ tham quan. Nhân viên sẽ xác nhận và kích hoạt mã QR của bạn.";
  }
  $("prOrder").textContent = codes.length > 1 ? `${codes[0]} +${codes.length - 1}` : codes[0];
  $("prTime").textContent = Format.dateTime(first.paid_at || first.created_at || new Date());
  $("prMethod").textContent = METHODS[first.payment_method] || METHODS.online;
  $("prCountPill").textContent = `${tickets.length} mã vé · ${qty} khách`;
  $("prEmail").textContent = first.email || "";
  $("prPhone").textContent = first.phone || "";
  $("prMine").href = CustomerService.isLoggedIn() ? Helpers.routeUrl("MY_TICKETS") : Helpers.routeUrl("ACCOUNT_LOGIN", { next: "my-tickets.html" });
  $("prPrint").addEventListener("click", () => window.print());

  /* ---------- Thẻ vé: nhân bản thẻ mẫu cho từng vé ---------- */
  const box = $("prTickets");
  const tpl = box.querySelector("[data-tpl]");
  tpl.remove();
  tickets.forEach((t) => {
    const el = tpl.cloneNode(true);
    const f = (k) => el.querySelector(`[data-f="${k}"]`);
    f("museum").textContent = t.museum_name || museum?.name || "";
    f("address").textContent = museum?.address || "";
    f("name").textContent = t.customer_name;
    f("date").textContent = Format.date(t.visit_date + "T00:00");
    f("slot").textContent = t.time_slot || "Cả ngày";
    f("qty").textContent = `${String(t.quantity).padStart(2, "0")} vé vào cổng`;
    f("type").textContent = `${String(t.quantity).padStart(2, "0")} ${t.type_name || "Vé tham quan"}`;
    f("unit").textContent = money(t.total);
    f("totalLabel").textContent = t.status === "paid" ? "Tổng tiền đã thanh toán" : "Số tiền cần thanh toán tại quầy";
    f("total").textContent = money(t.total);
    f("code").textContent = t.code;
    BookingService.renderQr(f("qr"), t, 128);
    box.appendChild(el);
  });

  show("state-success");
})();
