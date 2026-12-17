/* survey.js — Khảo sát hài lòng (pages/survey.html?code=TK...)
   Câu hỏi lấy từ GET /survey-config (cán bộ sửa ở trang survey-builder), gửi bằng POST /surveys.
   Có mã vé: backend chỉ nhận khi vé đã qua cổng (used) và mỗi vé khảo sát 1 lần. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => Format.escape(s ?? "");
  const STAR_OFF = "star-btn p-1 text-surface-container-highest hover:text-secondary-container transition-colors focus:outline-none";
  const STAR_ON = "star-btn p-1 text-secondary hover:text-secondary-container transition-colors focus:outline-none";
  const ID_ON = "px-3 py-1.5 rounded-lg font-label-md text-label-md transition-all font-semibold bg-surface-container-lowest text-primary shadow-sm";
  const ID_OFF = "px-3 py-1.5 rounded-lg font-label-md text-label-md transition-all font-semibold text-on-surface-variant hover:text-on-surface";

  const code = (Helpers.query("code") || "").trim().toUpperCase();
  const config = await SurveyService.getConfig().catch(() => structuredClone(SurveyService.DEFAULT_CONFIG));
  const labels = config.star_labels || SurveyService.DEFAULT_CONFIG.star_labels;
  const questions = (config.questions || []).filter((q) => q.enabled !== false);
  const ratingQs = questions.filter((q) => q.type === "rating");
  const textQ = questions.find((q) => q.type === "text");
  const scores = {};
  let named = true;

  /* ---------- Tiêu đề & câu hỏi ---------- */
  if (config.title) $("svTitle").textContent = config.title;
  if (config.intro) $("svIntro").textContent = config.intro;
  $("svCriteria").innerHTML = ratingQs
    .map(
      (q, i) => `
<div class="criterion-group p-5 rounded-2xl bg-surface-container-low transition-all duration-200" data-key="${esc(q.key)}">
  <div class="flex flex-col md:flex-row md:items-start justify-between gap-4">
    <div class="max-w-md space-y-1">
      <div class="flex items-center gap-2">
        <span class="w-6 h-6 rounded-full bg-primary-container text-on-primary font-label-md text-label-md flex items-center justify-center font-bold">${i + 1}</span>
        <h4 class="font-title-md text-title-md text-primary font-bold">${esc(q.title)}${q.required ? ' <span class="text-error">*</span>' : ""}</h4>
      </div>
      ${q.hint ? `<p class="font-body-sm text-body-sm text-on-surface-variant pl-8">${esc(q.hint)}</p>` : ""}
    </div>
    <div class="flex flex-col items-end gap-1.5 pl-8 md:pl-0">
      <div class="flex items-center gap-1 rating-stars">
        ${[1, 2, 3, 4, 5].map((v) => `<button class="${STAR_OFF}" data-val="${v}" type="button" aria-label="${v} sao"><span class="material-symbols-outlined text-[32px]">star</span></button>`).join("")}
      </div>
      <span class="rating-label font-label-md text-label-md text-on-surface-variant italic">Chưa đánh giá</span>
    </div>
  </div>
</div>`
    )
    .join("");
  if (textQ) {
    $("svCommentLabel").textContent = textQ.title;
    if (textQ.placeholder) $("feedback-text").placeholder = textQ.placeholder;
  } else $("feedback-text").closest(".space-y-2").classList.add("hidden");

  /* ---------- Chấm sao ---------- */
  $("svCriteria").addEventListener("click", (e) => {
    const btn = e.target.closest(".star-btn");
    if (!btn) return;
    const group = btn.closest(".criterion-group");
    const val = Number(btn.dataset.val);
    scores[group.dataset.key] = val;
    group.querySelectorAll(".star-btn").forEach((s) => {
      const on = Number(s.dataset.val) <= val;
      s.className = on ? STAR_ON : STAR_OFF;
      s.querySelector(".material-symbols-outlined").style.fontVariationSettings = `'FILL' ${on ? 1 : 0}`;
    });
    const label = group.querySelector(".rating-label");
    label.textContent = labels[val - 1] || "";
    label.className = "rating-label font-label-md text-label-md font-bold text-secondary";
    progress();
  });

  const counter = $("char-counter");
  $("feedback-text").addEventListener("input", (e) => {
    counter.textContent = e.target.value.length;
    progress();
  });

  function progress() {
    const total = ratingQs.length + (textQ ? 1 : 0);
    const done = ratingQs.filter((q) => scores[q.key]).length + (textQ && $("feedback-text").value.trim() ? 1 : 0);
    const pct = total ? Math.round((done / total) * 100) : 0;
    $("progress-fill").style.width = pct + "%";
    $("progress-percent").textContent = pct === 100 ? "Hoàn thành 100%" : pct + "%";
  }

  /* ---------- Kèm tên / ẩn danh ---------- */
  const me = CustomerService.current();
  function setIdentity(v) {
    named = v;
    $("btn-opt-named").className = v ? ID_ON : ID_OFF;
    $("btn-opt-anon").className = v ? ID_OFF : ID_ON;
  }
  $("btn-opt-named").addEventListener("click", () => setIdentity(true));
  $("btn-opt-anon").addEventListener("click", () => setIdentity(false));

  /* ---------- Thông tin vé / bảo tàng ---------- */
  let ticket = null;
  let museumId = Number(Helpers.query("museum_id")) || 1;
  if (code) {
    try {
      ticket = await BookingService.ticket(code);
      museumId = ticket.museum_id || 1;
    } catch (e) {
      Notify.error(e.message || "Không tìm thấy vé " + code);
    }
  }
  const museum = await MuseumService.get(museumId).catch(() => ({}));
  $("svCrumb").textContent = code ? "Đánh giá chuyến đi " + code : "Khảo sát trải nghiệm";
  $("svCode").textContent = code || "Khảo sát chung";
  $("svMuseum").textContent = ticket?.museum_name || museum.name || "Bảo tàng";
  if (museum.image_url) $("svImg").src = museum.image_url;
  if (ticket) {
    $("svDate").textContent = Format.date(ticket.visit_date);
    $("svSlot").textContent = ticket.time_slot || "Cả ngày";
    $("svType").textContent = `${ticket.type_name || "Vé tham quan"} × ${ticket.quantity}`;
    $("svState").textContent = ticket.status === "used" ? "Đã tham quan" : "Chưa qua cổng";
  } else {
    ["svDate", "svSlot", "svType"].forEach((id) => $(id).parentElement.classList.add("hidden"));
    $("svState").classList.add("hidden");
  }
  const fullName = ticket?.customer_name || me?.full_name || "";
  $("btn-opt-named").textContent = fullName || "Kèm họ tên";
  if (!fullName) setIdentity(false);

  /* Gợi ý bảo tàng khác */
  try {
    const res = await MuseumService.list({ pageSize: 12 });
    const others = (res.items || res).filter((m) => String(m.id) !== String(museumId));
    const next = others[Math.floor(Math.random() * others.length)];
    if (next) {
      $("svNextName").textContent = next.name;
      if (next.image_url) $("svNextImg").src = next.image_url;
      $("svNextLink").href = Helpers.routeUrl("MUSEUM_DETAIL", { id: next.id });
    }
  } catch {
    /* bỏ qua phần gợi ý */
  }

  /* ---------- Gửi khảo sát ---------- */
  $("submit-survey-btn").addEventListener("click", async () => {
    const missing = ratingQs.find((q) => q.required && !scores[q.key]);
    if (missing) return Notify.error("Vui lòng chấm điểm: " + missing.title);
    if (!ratingQs.some((q) => scores[q.key])) return Notify.error("Vui lòng chấm điểm ít nhất 1 tiêu chí");

    const payload = {
      museum_id: museumId,
      ticket_code: ticket ? code : "",
      full_name: named && fullName ? fullName : "Ẩn danh",
      comment: $("feedback-text").value.trim(),
    };
    ratingQs.forEach((q) => (payload[q.key] = scores[q.key] || null));

    const btn = $("submit-survey-btn");
    btn.disabled = true;
    $("svSubmitText").textContent = "Đang gửi...";
    try {
      if (API_CONFIG.USE_MOCK && payload.ticket_code) {
        if (ticket.status !== "used") throw new Error("Chỉ khảo sát được sau khi đã vào tham quan bằng vé này");
        if ((await SurveyService.list({ ticket_code: payload.ticket_code })).some((s) => s.ticket_code === payload.ticket_code))
          throw new Error("Vé này đã được khảo sát, cảm ơn quý khách");
      }
      await SurveyService.submit(API_CONFIG.USE_MOCK ? { ...payload, created_at: new Date().toISOString() } : payload);
      $("svMine").href = CustomerService.isLoggedIn() ? Helpers.routeUrl("MY_TICKETS") : Helpers.routeUrl("HOME");
      $("svMine").querySelector("span:last-child").textContent = CustomerService.isLoggedIn() ? "Quay lại Vé của tôi" : "Về trang chủ";
      openModal();
      btn.classList.add("hidden");
    } catch (err) {
      Notify.error(err.message || "Gửi khảo sát không thành công");
    } finally {
      btn.disabled = false;
      $("svSubmitText").textContent = "Gửi đánh giá";
    }
  });

  function openModal() {
    $("thank-you-modal").classList.remove("opacity-0", "pointer-events-none");
    $("thank-you-card").classList.replace("scale-95", "scale-100");
  }
  function closeModal() {
    $("thank-you-modal").classList.add("opacity-0", "pointer-events-none");
    $("thank-you-card").classList.replace("scale-100", "scale-95");
  }
  $("svClose").addEventListener("click", closeModal);
  document.addEventListener("keydown", (e) => e.key === "Escape" && closeModal());

  progress();
})();
