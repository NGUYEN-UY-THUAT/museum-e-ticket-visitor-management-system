/* Thay cho vehicle.service.js trong mẫu: đặt vé, phát hành vé QR, soát vé.
   USE_MOCK = false + cán bộ đã đăng nhập: danh sách vé, soát vé, thu tiền, hủy vé gọi API /staff/... (Back_end/apps/staff). */
const STAFF_API = () => !API_CONFIG.USE_MOCK && !!localStorage.getItem(APP_CONFIG.TOKEN_KEY);
const ticketCode = (t) => encodeURIComponent(t.code);

window.TicketService = {
  types: async () => (await ApiService.get(API_CONFIG.ENDPOINTS.TICKET_TYPES)).sort((a, b) => a.id - b.id),
  /** Trang quản trị: cả loại vé đã ngừng bán (USE_MOCK = false: /manager/ticket-types) */
  adminTypes: async () => (await ApiService.get(API_CONFIG.USE_MOCK ? API_CONFIG.ENDPOINTS.TICKET_TYPES : API_CONFIG.ENDPOINTS.MANAGER_TICKET_TYPES)).sort((a, b) => a.id - b.id),
  saveType(t) {
    const E = API_CONFIG.USE_MOCK ? API_CONFIG.ENDPOINTS.TICKET_TYPES : API_CONFIG.ENDPOINTS.MANAGER_TICKET_TYPES;
    const { id, created_at: _c, ...body } = t;
    if (!API_CONFIG.USE_MOCK) body.active = !!Number(body.active ?? 1);
    return id ? ApiService.put(`${E}/${id}`, API_CONFIG.USE_MOCK ? t : body) : ApiService.post(E, API_CONFIG.USE_MOCK ? t : body);
  },
  list: (filter = {}) => ApiService.get(STAFF_API() ? API_CONFIG.ENDPOINTS.STAFF_TICKETS : API_CONFIG.ENDPOINTS.TICKETS, filter),
  get: (id) => ApiService.get(`${API_CONFIG.ENDPOINTS.TICKETS}/${id}`),
  async findByCode(code) {
    const list = await ApiService.get(API_CONFIG.ENDPOINTS.TICKETS, { code: code.trim().toUpperCase() });
    return list[0] || null;
  },
  /** Đặt vé: tính tổng tiền, sinh mã vé dùng cho QR */
  async book({ customer_name, email, phone, ticket_type_id, quantity, visit_date, paid = true, museum_id, time_slot, payment_method }) {
    // Backend tự tính tiền, sinh mã vé và kiểm tra sức chứa khung giờ
    if (!API_CONFIG.USE_MOCK)
      return ApiService.post(API_CONFIG.ENDPOINTS.TICKETS, { customer_name, email, phone, ticket_type_id: Number(ticket_type_id), quantity: Number(quantity), visit_date, museum_id, time_slot, payment_method, status: paid ? "paid" : "pending" });
    const types = await this.types();
    const type = types.find((t) => String(t.id) === String(ticket_type_id));
    if (!type) throw new Error("Loại vé không hợp lệ");
    return ApiService.post(API_CONFIG.ENDPOINTS.TICKETS, {
      code: Helpers.uid("TK").slice(0, 10),
      customer_name,
      email,
      phone,
      ticket_type_id: Number(ticket_type_id),
      quantity: Number(quantity),
      visit_date,
      total: type.price * Number(quantity),
      status: paid ? "paid" : "pending",
    });
  },
  update: (id, data) => ApiService.put(`${API_CONFIG.ENDPOINTS.TICKETS}/${id}`, data),
  /** Bán vé tại quầy: khách trả tiền ngay (email không bắt buộc) */
  async sell(d) {
    if (STAFF_API())
      return ApiService.post(API_CONFIG.ENDPOINTS.STAFF_TICKETS, { ...d, ticket_type_id: Number(d.ticket_type_id), quantity: Number(d.quantity) });
    const t = await this.book(d);
    if (d.time_slot) await this.update(t.id, { time_slot: d.time_slot, sold_by: AuthService.user()?.username, channel: "counter" });
    return { ...t, time_slot: d.time_slot };
  },
  /** Hủy vé (nhận cả vé hoặc id vé). Vé đã thanh toán: hủy tại quầy, tiền hoàn tính theo quy định */
  cancel(t, data = {}) {
    if (STAFF_API())
      return t.status === "pending"
        ? ApiService.post(`${API_CONFIG.ENDPOINTS.TICKETS}/${ticketCode(t)}/cancel`)
        : ApiService.post(`${API_CONFIG.ENDPOINTS.STAFF_TICKETS}/${ticketCode(t)}/cancel`, data);
    return this.update(t.id ?? t, { status: "cancelled" });
  },
  /** Thu tiền tại quầy cho vé chờ thanh toán */
  markPaid(t) {
    if (STAFF_API()) return ApiService.post(`${API_CONFIG.ENDPOINTS.STAFF_TICKETS}/${ticketCode(t)}/pay`);
    return this.update(t.id ?? t, { status: "paid" });
  },
  /** Kiểm soát lượt vào: kiểm tra mã QR và ghi nhận lượt vào */
  async checkIn(code, gate = "Cổng A") {
    // Backend kiểm tra vé, chuyển vé sang "Đã sử dụng" và ghi lịch sử trong 1 lần gọi
    if (STAFF_API()) return ApiService.post(API_CONFIG.ENDPOINTS.STAFF_CHECKINS, { code, gate });
    const staff = AuthService.user()?.username || "";
    const ticket = await this.findByCode(code);
    const log = (result) => ApiService.post(API_CONFIG.ENDPOINTS.CHECKIN, { ticket_code: code.toUpperCase(), gate, staff, checked_at: new Date().toISOString(), result });
    if (!ticket) {
      await log("not_found");
      return { ok: false, message: "Không tìm thấy vé" };
    }
    if (ticket.status === "used") {
      await log("used");
      return { ok: false, ticket, message: "Vé đã được sử dụng lúc " + Format.dateTime(ticket.used_at) };
    }
    if (ticket.status === "cancelled") {
      await log("cancelled");
      return { ok: false, ticket, message: "Vé đã bị hủy" };
    }
    if (ticket.status === "pending") {
      await log("unpaid");
      return { ok: false, ticket, message: "Vé chưa thanh toán" };
    }
    if (ticket.visit_date !== Format.isoDate()) {
      await log("wrong_date");
      return { ok: false, ticket, message: "Vé dành cho ngày " + Format.date(ticket.visit_date) };
    }
    await this.update(ticket.id, { status: "used", used_at: new Date().toISOString() });
    await log("ok");
    return { ok: true, ticket, message: `Hợp lệ - ${ticket.quantity} khách` };
  },
  /** Tra cứu vé không cần tài khoản. Mã vé (TK...) tra thẳng; email / SĐT phải xác minh OTP (needsOtp) */
  isTicketCode: (k) => /^TK[A-Z0-9]{4,}$/i.test(String(k || "").trim()),
  async lookup(keyword) {
    const k = String(keyword || "").trim();
    if (!k) return [];
    if (this.isTicketCode(k)) {
      const t = await this.findByCode(k);
      return t ? [t] : [];
    }
    if (!API_CONFIG.USE_MOCK) throw new Error("Tra cứu theo email hoặc số điện thoại cần mã xác nhận");
    const field = k.includes("@") ? "email" : "phone";
    return ApiService.get(API_CONFIG.ENDPOINTS.TICKETS, { [field]: field === "email" ? k.toLowerCase() : k.replace(/\s/g, "") });
  },
  /** Bước 1 tra cứu bằng email / SĐT: gửi OTP tới email đã dùng khi đặt vé -> {message, sent_to?, demo_otp?} */
  requestLookupOtp: (contact) =>
    API_CONFIG.USE_MOCK ? Promise.resolve({ message: "Chế độ dữ liệu mẫu: nhập 000000", demo_otp: "000000" }) : ApiService.post(API_CONFIG.ENDPOINTS.TICKETS + "/lookup/otp", { contact }),
  /** Bước 2: đúng OTP thì trả danh sách vé */
  async verifyLookup(contact, otp) {
    if (!API_CONFIG.USE_MOCK) return ApiService.post(API_CONFIG.ENDPOINTS.TICKETS + "/lookup", { contact, otp });
    if (String(otp).trim() !== "000000") throw new Error("Mã xác nhận không đúng");
    return this.lookup(contact);
  },
  /** Yêu cầu đổi giờ / hủy vé (cán bộ duyệt ở trang quản trị) */
  createRequest(data) {
    return ApiService.post(API_CONFIG.ENDPOINTS.TICKET_REQUESTS, { ...data, status: "pending" });
  },
  /** Có ticket_code: yêu cầu của 1 vé (trang khách). Không có: mọi yêu cầu (trang quản trị) */
  requests: (filter = {}) =>
    ApiService.get(STAFF_API() && !filter.ticket_code ? API_CONFIG.ENDPOINTS.STAFF_TICKET_REQUESTS : API_CONFIG.ENDPOINTS.TICKET_REQUESTS, filter),
  /** Lịch sử soát vé; backend trả code / staff_name -> đổi về ticket_code / staff như dữ liệu mẫu */
  async checkins(filter = {}) {
    if (!STAFF_API()) return ApiService.get(API_CONFIG.ENDPOINTS.CHECKIN, filter);
    const rows = await ApiService.get(API_CONFIG.ENDPOINTS.STAFF_CHECKINS, filter);
    return rows.map((c) => ({ ...c, ticket_code: c.code, staff: c.staff_name }));
  },
};
