/* group-booking.js — Đặt vé đoàn (pages/group-booking.html)
   USE_MOCK = false: POST /groups (backend kiểm tra quy mô 15–200 khách, đăng ký trước ≥ 2 ngày, bảo tàng mở cửa)
                     GET  /groups?phone= | ?email= để trưởng đoàn tra cứu tình trạng duyệt.
   USE_MOCK = true : lưu vào bảng "groups" trong localStorage. */

PublicNavbar.render();
SiteFooter.render();

(async function () {
  const $ = (id) => document.getElementById(id);
  const esc = (s) => Format.escape(s ?? "");
  const E = API_CONFIG.ENDPOINTS;
  const MIN_DAYS_AHEAD = 2; // khớp MUSEUM["GROUP_MIN_DAYS_AHEAD"] ở backend
  const STATUS = {
    pending: ["Chờ duyệt", "bg-secondary-container text-on-secondary-container"],
    approved: ["Đã duyệt", "bg-tertiary-container text-on-tertiary"],
    rejected: ["Từ chối", "bg-error-container text-on-error-container"],
    cancelled: ["Đã hủy", "bg-surface-container-highest text-on-surface-variant"],
    checked_in: ["Đã đón đoàn", "bg-surface-container-highest text-on-surface-variant"],
  };

  const opts = await BookingService.options();
  const minSize = opts.group_min_size || 15;
  const maxSize = opts.group_max_size || 200;

  /* ---------- Bảo tàng, khung giờ, ngày ---------- */
  try {
    const res = await MuseumService.list({ pageSize: 50 });
    const list = res.items || res;
    const pre = Helpers.query("museum_id");
    $("gbMuseum").innerHTML = list.map((m) => `<option value="${m.id}"${String(m.id) === pre ? " selected" : ""}>${esc(m.name)}${m.address ? " (" + esc(m.address) + ")" : ""}</option>`).join("");
  } catch {
    $("gbMuseum").innerHTML = '<option value="1">Bảo tàng Lịch sử Quốc gia</option>';
  }
  $("gbSlot").innerHTML = '<option value="">Linh hoạt (cán bộ sắp xếp)</option>' + (opts.time_slots || []).map((s) => `<option value="${esc(s)}">${esc(s)}</option>`).join("");
  const minDate = new Date();
  minDate.setDate(minDate.getDate() + MIN_DAYS_AHEAD);
  $("gbDate").min = Format.isoDate(minDate);
  const maxDate = new Date();
  maxDate.setDate(maxDate.getDate() + (opts.booking_days_ahead || 60));
  $("gbDate").max = Format.isoDate(maxDate);

  /* ---------- Gợi ý ưu đãi theo quy mô ---------- */
  const size = $("total-visitor-input");
  size.min = minSize;
  size.max = maxSize;
  function hint() {
    const n = Number(size.value) || 0;
    let badge = "Ưu đãi đoàn";
    let note = `Đoàn từ ${minSize} đến ${maxSize} khách. Mức ưu đãi chính thức được cán bộ bảo tàng xác nhận khi duyệt hồ sơ.`;
    if (n && n < minSize) {
      badge = "Chưa đủ";
      note = `Đoàn khách cần tối thiểu ${minSize} người. Đoàn nhỏ hơn vui lòng đặt vé lẻ.`;
    } else if (n > maxSize) {
      badge = "Vượt mức";
      note = `Mỗi hồ sơ tối đa ${maxSize} khách. Đoàn lớn hơn vui lòng chia thành nhiều hồ sơ.`;
    } else if (n) {
      const pct = n > 100 ? 25 : n > 50 ? 20 : n >= 20 ? 15 : 0;
      badge = pct ? `Dự kiến giảm ${pct}%` : "Ưu đãi đoàn";
      note = `Đoàn ${n} khách${pct ? `: dự kiến được giảm ${pct}% trên giá vé niêm yết` : ""}. Mức ưu đãi chính thức được xác nhận khi duyệt hồ sơ.`;
    }
    $("discount-badge").textContent = badge;
    $("discount-note").textContent = note;
  }
  size.addEventListener("input", hint);

  /* Thành phần đoàn: tự cộng vào tổng số khách nếu người dùng nhập */
  ["gbStudents", "gbAdults", "gbForeign"].forEach((id) =>
    $(id).addEventListener("input", () => {
      const sum = ["gbStudents", "gbAdults"].reduce((s, k) => s + (Number($(k).value) || 0), 0);
      if (sum) {
        size.value = sum;
        hint();
      }
    })
  );

  /* Điền sẵn thông tin khách đã đăng nhập */
  const me = CustomerService.current();
  if (me) {
    $("gbLeader").value = me.full_name || "";
    $("gbPhone").value = me.phone || "";
    $("gbEmail").value = me.email || "";
  }

  /* ---------- Gửi hồ sơ ---------- */
  function buildNote() {
    const parts = [];
    if ($("gbRole").value.trim()) parts.push("Chức vụ: " + $("gbRole").value.trim());
    if ($("gbTax").value.trim()) parts.push("MST xuất VAT: " + $("gbTax").value.trim());
    const comp = [
      ["gbStudents", "HS/SV"],
      ["gbAdults", "người lớn/giáo viên"],
      ["gbForeign", "khách quốc tế"],
    ]
      .filter(([id]) => Number($(id).value) > 0)
      .map(([id, label]) => `${Number($(id).value)} ${label}`);
    if (comp.length) parts.push("Thành phần: " + comp.join(", "));
    const services = [...document.querySelectorAll("[data-service]:checked")].map((c) => c.dataset.service);
    if (services.length) parts.push("Dịch vụ thêm: " + services.join(", "));
    if ($("gbNote").value.trim()) parts.push($("gbNote").value.trim());
    return parts.join(". ").slice(0, 1000);
  }

  $("gbForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = {
      museum_id: Number($("gbMuseum").value) || 1,
      group_name: $("gbGroup").value.trim(),
      leader_name: $("gbLeader").value.trim(),
      phone: $("gbPhone").value.replace(/\s/g, ""),
      email: $("gbEmail").value.trim().toLowerCase(),
      size: Number(size.value),
      visit_date: $("gbDate").value,
      time_slot: $("gbSlot").value,
      guide_required: $("gbGuide").checked ? 1 : 0,
      note: buildNote(),
    };
    const errors = Validation.validate(data, {
      group_name: [[Validation.required, "Vui lòng nhập tên trường / tổ chức"]],
      leader_name: [[Validation.required, "Vui lòng nhập người đại diện đoàn"]],
      phone: [[Validation.phone, "Số điện thoại không hợp lệ"]],
      email: [[Validation.email, "Email không hợp lệ"]],
      visit_date: [
        [Validation.required, "Vui lòng chọn ngày tham quan"],
        [(v) => v >= $("gbDate").min, `Đoàn khách cần đăng ký trước ít nhất ${MIN_DAYS_AHEAD} ngày`],
      ],
      size: [[(v) => v >= minSize && v <= maxSize, `Số khách phải từ ${minSize} đến ${maxSize} người`]],
    });
    const first = Object.values(errors)[0];
    if (first) return Notify.error(first);

    const btn = $("gbSubmit");
    btn.disabled = true;
    $("gbSubmitText").textContent = "Đang gửi hồ sơ...";
    try {
      const g = await ApiService.post(E.GROUPS, API_CONFIG.USE_MOCK ? { ...data, status: "pending", created_at: new Date().toISOString() } : data);
      $("gbCode").textContent = "#" + (g.id ?? "");
      $("gbCodeEmail").textContent = data.email;
      $("success-modal").classList.remove("hidden");
      $("gbForm").reset();
      $("gbGuide").checked = true;
      hint();
      $("gbLookupInput").value = data.phone;
      lookup(data.phone);
    } catch (err) {
      Notify.error(err.message || "Gửi hồ sơ không thành công");
    } finally {
      btn.disabled = false;
      $("gbSubmitText").textContent = "Gửi Yêu Cầu Đặt Vé Đoàn";
    }
  });
  $("gbClose").addEventListener("click", () => $("success-modal").classList.add("hidden"));

  /* ---------- Tra cứu hồ sơ ---------- */
  async function lookup(value) {
    const v = String(value || "").trim();
    const box = $("gbResults");
    if (!v) return (box.innerHTML = "");
    const q = v.includes("@") ? { email: v.toLowerCase() } : { phone: v.replace(/\s/g, "") };
    box.innerHTML = '<p class="font-body-sm text-body-sm text-on-surface-variant">Đang tra cứu...</p>';
    try {
      let rows = await ApiService.get(E.GROUPS, q);
      if (API_CONFIG.USE_MOCK) rows = rows.filter((g) => (q.email ? g.email === q.email : g.phone === q.phone));
      rows.sort((a, b) => b.id - a.id);
      box.innerHTML = rows.length
        ? rows.map(row).join("")
        : '<p class="font-body-sm text-body-sm text-on-surface-variant">Không tìm thấy hồ sơ đoàn nào với thông tin này.</p>';
    } catch (err) {
      box.innerHTML = `<p class="font-body-sm text-body-sm text-error">${esc(err.message)}</p>`;
    }
  }
  function row(g) {
    const [label, cls] = STATUS[g.status] || [g.status, "bg-surface-container text-on-surface-variant"];
    return `
<div class="rounded-2xl bg-surface-container-low p-5 space-y-3">
  <div class="flex flex-wrap items-center gap-2.5">
    <span class="font-title-md text-title-md text-primary font-bold">Hồ sơ #${esc(g.id)}</span>
    <span class="px-3 py-0.5 rounded-full ${cls} font-label-sm text-label-sm font-semibold">${esc(label)}</span>
  </div>
  <p class="font-body-md text-body-md text-on-surface font-semibold">${esc(g.group_name)} · ${esc(g.leader_name)}</p>
  <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
    <div><span class="block font-label-sm text-label-sm text-on-surface-variant">Ngày & khung giờ</span><span class="block font-body-sm text-body-sm text-primary font-semibold mt-0.5">${Format.date(g.visit_date)} • ${esc(g.time_slot || "Linh hoạt")}</span></div>
    <div><span class="block font-label-sm text-label-sm text-on-surface-variant">Quy mô đoàn</span><span class="block font-body-sm text-body-sm text-primary font-semibold mt-0.5">${esc(g.size)} khách</span></div>
    <div><span class="block font-label-sm text-label-sm text-on-surface-variant">Thuyết minh viên</span><span class="block font-body-sm text-body-sm text-primary font-semibold mt-0.5">${Number(g.guide_required) ? "Có" : "Không"}</span></div>
    <div><span class="block font-label-sm text-label-sm text-on-surface-variant">Liên hệ</span><span class="block font-body-sm text-body-sm text-primary font-semibold mt-0.5">${esc(g.phone)}</span></div>
  </div>
  ${g.status === "rejected" && (g.staff_note || g.reject_reason) ? `<p class="font-body-sm text-body-sm text-error">Lý do: ${esc(g.staff_note || g.reject_reason)}</p>` : ""}
</div>`;
  }
  $("gbLookupForm").addEventListener("submit", (e) => {
    e.preventDefault();
    lookup($("gbLookupInput").value);
  });

  hint();
})();
