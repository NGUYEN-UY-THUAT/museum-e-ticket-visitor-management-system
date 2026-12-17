/* USE_MOCK = false: trang khách gọi /events; trang quản trị gọi /manager/events (quản lý) và
   /staff/event-registrations, /staff/event-checkins (điểm danh, mọi cán bộ). */
window.EventService = {
  list: (filter = {}) => ApiService.get(API_CONFIG.ENDPOINTS.EVENTS, filter),
  /** Danh sách cho trang quản trị (kể cả sự kiện đã hủy) */
  adminList: (filter = {}) => ApiService.get(API_CONFIG.USE_MOCK ? API_CONFIG.ENDPOINTS.EVENTS : API_CONFIG.ENDPOINTS.MANAGER_EVENTS, filter),
  get: (id) => ApiService.get(`${API_CONFIG.ENDPOINTS.EVENTS}/${id}`),
  save(e) {
    const E = API_CONFIG.USE_MOCK ? API_CONFIG.ENDPOINTS.EVENTS : API_CONFIG.ENDPOINTS.MANAGER_EVENTS;
    if (API_CONFIG.USE_MOCK) return e.id ? ApiService.put(`${E}/${e.id}`, e) : ApiService.post(E, { ...e, registered: 0 });
    // Backend tự tính số người đã đăng ký; trạng thái chỉ đổi tay sang "cancelled"
    const { registered: _r, remaining: _m, id, ...body } = e;
    if (body.status !== "cancelled") delete body.status;
    return id ? ApiService.put(`${E}/${id}`, body) : ApiService.post(E, body);
  },
  remove: (id) => ApiService.delete(`${API_CONFIG.USE_MOCK ? API_CONFIG.ENDPOINTS.EVENTS : API_CONFIG.ENDPOINTS.MANAGER_EVENTS}/${id}`),
  registrations: (event_id) => ApiService.get(API_CONFIG.USE_MOCK ? API_CONFIG.ENDPOINTS.REGISTRATIONS : API_CONFIG.ENDPOINTS.STAFF_EVENT_REGISTRATIONS, { event_id }),
  /** Điểm danh bằng mã đăng ký (QR hoặc gõ tay): {ok, result: ok|already|other_event|not_found|cancelled, message, registration} */
  async checkIn(code, event_id) {
    if (!API_CONFIG.USE_MOCK) return ApiService.post(API_CONFIG.ENDPOINTS.STAFF_EVENT_CHECKINS, { code, event_id: Number(event_id) });
    const c = String(code || "").trim().toUpperCase();
    const all = await ApiService.get(API_CONFIG.ENDPOINTS.REGISTRATIONS);
    const r = all.find((x) => x.code.toUpperCase() === c);
    if (!r) return { ok: false, result: "not_found", message: `Mã “${c}” không có trong hệ thống`, registration: null };
    if (String(r.event_id) !== String(event_id)) {
      const ev = await this.get(r.event_id).catch(() => null);
      return { ok: false, result: "other_event", message: "Mã thuộc sự kiện khác", registration: r, event_title: ev?.title || "" };
    }
    if (r.checked_in) return { ok: false, result: "already", message: "Khách đã điểm danh trước đó", registration: r };
    const saved = await ApiService.put(`${API_CONFIG.ENDPOINTS.REGISTRATIONS}/${r.id}`, { checked_in: 1, checked_in_at: new Date().toISOString() });
    return { ok: true, result: "ok", message: "Điểm danh thành công", registration: saved };
  },
  undoCheckIn(id) {
    if (!API_CONFIG.USE_MOCK) return ApiService.post(`${API_CONFIG.ENDPOINTS.STAFF_EVENT_REGISTRATIONS}/${id}/undo-checkin`, {});
    return ApiService.put(`${API_CONFIG.ENDPOINTS.REGISTRATIONS}/${id}`, { checked_in: 0, checked_in_at: null });
  },
  /** Khách đăng ký tham dự sự kiện, kiểm tra còn chỗ */
  async register(event_id, { full_name, email, phone, attendees = 1 }) {
    // Backend tự kiểm tra còn chỗ, sinh mã đăng ký và cộng số người đã đăng ký
    if (!API_CONFIG.USE_MOCK) return ApiService.post(API_CONFIG.ENDPOINTS.REGISTRATIONS, { event_id: Number(event_id), full_name, email, phone, attendees: Number(attendees) });
    const ev = await this.get(event_id);
    const n = Number(attendees);
    if (ev.status !== "upcoming") throw new Error("Sự kiện không còn nhận đăng ký");
    if (ev.registered + n > ev.capacity) throw new Error(`Chỉ còn ${ev.capacity - ev.registered} chỗ`);
    const reg = await ApiService.post(API_CONFIG.ENDPOINTS.REGISTRATIONS, { event_id: Number(event_id), full_name, email, phone, attendees: n, code: Helpers.uid("EV").slice(0, 8), checked_in: 0 });
    await ApiService.put(`${API_CONFIG.ENDPOINTS.EVENTS}/${event_id}`, { registered: ev.registered + n });
    return reg;
  },
};
