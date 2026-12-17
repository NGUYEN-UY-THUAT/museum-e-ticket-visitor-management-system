/* ticket-lookup.js — Tra cứu vé không cần tài khoản (pages/ticket-lookup.html)
   Bắt buộc đăng nhập tài khoản khách; chỉ tra trong vé của chính tài khoản đó (GET /customers/me/tickets). */
PublicNavbar.render();
SiteFooter.render();

(function () {
  const $ = (id) => document.getElementById(id);
  const form = $("lookupForm");
  const esc = Format.escape;
  let types = [];


  /** Che bớt thông tin cá nhân khi tra cứu không đăng nhập */
  const maskName = (n) => String(n || "").split(" ").map((w, i, a) => (i === a.length - 1 ? w : w[0] + ".")).join(" ");
  const maskPhone = (p) => (p ? String(p).slice(0, 3) + "****" + String(p).slice(-3) : "");
  const canChange = (t) => t.status === "paid" && t.visit_date >= Format.isoDate();

  function ticketCard(t) {
    const type = types.find((x) => String(x.id) === String(t.ticket_type_id));
    const st = APP_CONFIG.TICKET_STATUS[t.status] || { label: t.status, badge: "muted" };
    const code = encodeURIComponent(t.code);
    return `
      <article class="hh-card flex flex-col sm:flex-row gap-6">
        <div class="flex flex-col items-center gap-2 shrink-0">
          <div class="hh-qr${t.status === "used" || t.status === "cancelled" ? " opacity-40 grayscale" : ""}" data-qr="${esc(t.code)}"></div>
          <span class="font-label-md text-label-md text-primary tracking-widest">${esc(t.code)}</span>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p class="font-label-sm text-label-sm text-secondary uppercase tracking-wider font-semibold">Vé tham quan</p>
              <h3 class="font-headline-sm text-headline-sm text-primary">${esc(type ? type.name : "Vé điện tử")} × ${t.quantity}</h3>
            </div>
            <span class="hh-badge hh-badge--${st.badge}">${st.label}</span>
          </div>
          <dl class="grid grid-cols-2 gap-x-6 gap-y-3 mt-4 font-body-sm text-body-sm">
            <div><dt class="text-on-surface-variant">Ngày tham quan</dt><dd class="font-semibold text-on-surface">${Format.date(t.visit_date)}</dd></div>
            <div><dt class="text-on-surface-variant">Tổng tiền</dt><dd class="font-semibold text-on-surface">${Format.currency(t.total)}</dd></div>
            <div><dt class="text-on-surface-variant">Người đặt</dt><dd class="font-semibold text-on-surface">${esc(maskName(t.customer_name))}</dd></div>
            <div><dt class="text-on-surface-variant">Điện thoại</dt><dd class="font-semibold text-on-surface">${esc(maskPhone(t.phone))}</dd></div>
          </dl>
          <div class="flex flex-wrap gap-2 mt-5">
            <a class="hh-btn hh-btn--primary hh-btn--sm" href="ticket-detail.html?code=${code}"><span class="material-symbols-outlined">visibility</span> Xem vé chi tiết</a>
            ${canChange(t) ? `<a class="hh-btn hh-btn--soft hh-btn--sm" href="ticket-change.html?code=${code}"><span class="material-symbols-outlined">edit_calendar</span> Đổi giờ / Hủy vé</a>` : ""}
            ${t.status === "used" ? `<a class="hh-btn hh-btn--soft hh-btn--sm" href="survey.html?code=${code}"><span class="material-symbols-outlined">rate_review</span> Đánh giá chuyến đi</a>` : ""}
            ${t.status === "pending" ? `<a class="hh-btn hh-btn--gold hh-btn--sm" href="checkout.html?code=${code}"><span class="material-symbols-outlined">credit_card</span> Thanh toán ngay</a>` : ""}
          </div>
        </div>
      </article>`;
  }

  function drawQrs() {
    document.querySelectorAll("[data-qr]").forEach((box) => {
      if (window.QRCode) new QRCode(box, { text: box.dataset.qr, width: 128, height: 128, correctLevel: QRCode.CorrectLevel.M });
      else box.innerHTML = `<span class="hh-qr__fallback">${esc(box.dataset.qr)}</span>`;
    });
  }

  let mine = null; // vé của tài khoản, tải 1 lần

  /** Lọc vé của mình theo mã vé, tên bảo tàng, loại vé hoặc ngày (dd/mm/yyyy) */
  async function search(keyword) {
    const results = $("results");
    if (!mine) mine = await TicketService.mine();
    const q = Helpers.normalizeText(keyword);
    const list = !q ? mine : mine.filter((t) => Helpers.normalizeText(`${t.code} ${t.museum_name || ""} ${t.type_name || ""} ${Format.date(t.visit_date)} ${t.visit_date}`).includes(q));
    $("resultCount").textContent = list.length ? list.length + " vé" : "";
    if (!list.length) {
      results.innerHTML = `
        <div class="hh-card hh-empty">
          <span class="material-symbols-outlined">search_off</span>
          <p class="font-title-md text-title-md text-primary mt-2">${q ? `Không có vé nào của bạn khớp “${esc(keyword)}”` : "Tài khoản chưa có vé nào"}</p>
          <p class="font-body-sm text-body-sm mt-1">Chỉ hiện vé đặt bằng tài khoản này hoặc bằng email của tài khoản.</p>
        </div>`;
      return;
    }
    results.innerHTML = list.map(ticketCard).join("");
    drawQrs();
  }

  /** Chưa đăng nhập: không cho tra cứu, mời đăng nhập rồi quay lại trang này */
  if (!CustomerService.isLoggedIn()) {
    form.querySelectorAll("input, button").forEach((el) => (el.disabled = true));
    const next = "ticket-lookup.html" + location.search;
    $("results").innerHTML = `
      <div class="hh-card hh-empty">
        <span class="material-symbols-outlined">lock</span>
        <p class="font-title-md text-title-md text-primary mt-2">Vui lòng đăng nhập để tra cứu vé</p>
        <p class="font-body-sm text-body-sm mt-1">Để bảo vệ mã vé và mã QR, bạn chỉ xem được vé do chính tài khoản của mình đặt.</p>
        <div class="flex flex-wrap justify-center gap-2 mt-4">
          <a class="hh-btn hh-btn--primary" href="${Helpers.routeUrl("ACCOUNT_LOGIN", { next })}"><span class="material-symbols-outlined" style="font-size:20px;margin:0">login</span> Đăng nhập</a>
          <a class="hh-btn hh-btn--soft" href="account-register.html"><span class="material-symbols-outlined" style="font-size:20px;margin:0">person_add</span> Tạo tài khoản</a>
        </div>
      </div>`;
    return;
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const keyword = form.keyword.value.trim();
        history.replaceState(null, "", "?q=" + encodeURIComponent(keyword));
    Helpers.withBusy($("lookupBtn"), () => search(keyword).catch((err) => Notify.error(err.message)));
  });

  // Mở sẵn kết quả khi có ?q= hoặc ?code= trên URL
  TicketService.types().then((t) => {
    types = t;
    const q = Helpers.param("q") || Helpers.param("code");
    form.keyword.value = q || "";
    form.requestSubmit();
  });
})();
