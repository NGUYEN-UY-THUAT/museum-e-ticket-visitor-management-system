/* Luồng đặt vé của khách: chọn vé (ticket-selection) → thanh toán (checkout) → kết quả (payment-result).
   - Đơn đang chọn (bảo tàng, ngày, khung giờ, các loại vé) giữ trong sessionStorage giữa các bước.
   - Mỗi loại vé trong đơn là 1 vé điện tử (1 mã QR) vì bảng tickets lưu 1 loại vé / dòng.
   USE_MOCK = false: gọi backend Django (GET /time-slots, GET /ticket-types, POST /tickets, POST /tickets/<mã>/pay).
   USE_MOCK = true : dùng dữ liệu mẫu trong localStorage như các trang khác. */
window.BookingService = (function () {
  const DRAFT_KEY = "museum_booking_draft";
  const RESULT_KEY = "museum_booking_result";
  const E = () => API_CONFIG.ENDPOINTS;
  const mock = () => API_CONFIG.USE_MOCK;

  const read = (k) => {
    try {
      return JSON.parse(sessionStorage.getItem(k));
    } catch {
      return null;
    }
  };

  return {
    /* ---------- Đơn đang chọn ---------- */
    draft: () => read(DRAFT_KEY),
    saveDraft: (d) => sessionStorage.setItem(DRAFT_KEY, JSON.stringify(d)),
    clearDraft: () => sessionStorage.removeItem(DRAFT_KEY),
    /** Mã các vé vừa đặt (trang kết quả thanh toán đọc lại) */
    lastResult: () => read(RESULT_KEY),

    /** Quy định đặt vé: số vé tối đa / đơn, đặt trước tối đa bao nhiêu ngày */
    async options() {
      const fallback = { time_slots: APP_CONFIG.TIME_SLOTS, max_tickets_per_order: 10, booking_days_ahead: 60, group_min_size: 15, group_max_size: 200 };
      if (mock()) return fallback;
      try {
        return { ...fallback, ...(await ApiService.get("/options")) };
      } catch {
        return fallback;
      }
    },

    /** Loại vé đang bán của 1 bảo tàng */
    async types(museumId) {
      const list = mock() ? await TicketService.types() : await ApiService.get(E().TICKET_TYPES, { museum_id: museumId });
      return list.filter((t) => Number(t.active ?? 1) === 1 && (t.museum_id == null || String(t.museum_id) === String(museumId))).sort((a, b) => a.id - b.id);
    },

    /** Chỗ trống từng khung giờ trong 1 ngày: [{slot, capacity, booked, remaining, locked, closed}] */
    async slots(museum, date) {
      if (!mock()) return ApiService.get(E().TIME_SLOTS, { museum_id: museum.id, date });
      const cells = (await TimeSlotService.week(museum, date)).filter((c) => c.date === date);
      return cells.map((c) => ({ ...c, remaining: Math.max(0, c.capacity - c.booked) }));
    },

    /**
     * Tạo vé cho từng loại vé trong đơn rồi thanh toán (giả lập).
     * @param draft  đơn đang chọn
     * @param contact {customer_name, email, phone}
     * @param method "online" | "vnpay" | "momo" | "card" | "counter" (trả tại quầy: vé chờ thanh toán)
     * @returns danh sách vé đã tạo
     */
    async placeOrder(draft, contact, method = "online") {
      const counter = method === "counter";
      const created = [];
      try {
        for (const line of draft.lines) {
          const t = await TicketService.book({
            ...contact,
            museum_id: draft.museum_id,
            ticket_type_id: line.ticket_type_id,
            quantity: line.qty,
            visit_date: draft.visit_date,
            time_slot: draft.time_slot,
            payment_method: counter ? "counter" : "online",
            paid: false, // thanh toán ở bước sau
          });
          created.push(t);
        }
      } catch (e) {
        // 1 loại vé lỗi (ví dụ hết chỗ): hủy các vé chưa thanh toán vừa tạo để trả lại chỗ
        for (const t of created) await this.cancelUnpaid(t).catch(() => {});
        throw e;
      }
      const tickets = counter ? created : await Promise.all(created.map((t) => this.pay(t, method)));
      sessionStorage.setItem(RESULT_KEY, JSON.stringify({ codes: tickets.map((t) => t.code), method, at: Date.now() }));
      this.clearDraft();
      return tickets;
    },

    /** Thanh toán giả lập 1 vé chờ thanh toán */
    async pay(t, method = "online") {
      if (!mock()) return ApiService.post(`${E().TICKETS}/${encodeURIComponent(t.code)}/pay`, { method: ["vnpay", "momo", "card"].includes(method) ? method : "online" });
      return ApiService.put(`${E().TICKETS}/${t.id}`, { status: "paid", payment_method: method, paid_at: new Date().toISOString() });
    },

    cancelUnpaid(t) {
      if (!mock()) return ApiService.post(`${E().TICKETS}/${encodeURIComponent(t.code)}/cancel`);
      return ApiService.put(`${E().TICKETS}/${t.id}`, { status: "cancelled" });
    },

    /** Lấy 1 vé theo mã (kèm tên loại vé, tên bảo tàng, qr_url khi có backend) */
    async ticket(code) {
      if (!mock()) return ApiService.get(`${E().TICKETS}/code/${encodeURIComponent(code)}`);
      const t = await TicketService.findByCode(code);
      if (!t) throw new Error("Không tìm thấy vé");
      const type = (await TicketService.types()).find((x) => x.id === t.ticket_type_id);
      return { ...t, type_name: type?.name || "Vé tham quan" };
    },

    /** Vẽ mã QR của vé vào phần tử: có backend thì dùng ảnh qr_url, chế độ mẫu thì vẽ bằng qrcodejs */
    renderQr(el, t, size = 200) {
      if (!el) return;
      if (t.qr_url) el.innerHTML = `<img src="${Format.escape(t.qr_url)}" alt="Mã QR vé ${Format.escape(t.code)}" width="${size}" height="${size}" style="width:${size}px;height:${size}px;object-fit:contain" />`;
      else Helpers.renderQR(el, t.code, size);
    },
  };
})();
