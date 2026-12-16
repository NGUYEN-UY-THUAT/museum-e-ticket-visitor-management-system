/* Đơn hàng (mỗi vé điện tử là một đơn) + yêu cầu đổi giờ / hủy vé của khách.
   Bảng MySQL: tickets, ticket_requests(id, ticket_id, type, status, ..., processed_by, processed_at, reject_reason). */
window.OrderService = (function () {
  const EP = () => API_CONFIG.ENDPOINTS;

  return {
    /** Toàn bộ đơn, kèm tên loại vé và các yêu cầu của từng vé */
    async list() {
      const [tickets, types, requests] = await Promise.all([TicketService.list(), TicketService.types(), TicketService.requests()]);
      const typeName = Object.fromEntries(types.map((t) => [t.id, t.name]));
      return tickets.map((t) => {
        const reqs = requests.filter((r) => String(r.ticket_id) === String(t.id)).sort((a, b) => b.id - a.id);
        return { ...t, type_name: typeName[t.ticket_type_id] || "Vé tham quan", requests: reqs, pending_request: reqs.find((r) => r.status === "pending") || null };
      });
    },

    markPaid: (ticket) => TicketService.markPaid(ticket),

    /** Duyệt yêu cầu: đổi giờ -> cập nhật ngày/khung giờ; hủy -> vé "cancelled" + ghi số tiền hoàn.
        Backend thật làm cả hai bước (kiểm tra lại chỗ trống, tính tiền hoàn) trong 1 lần gọi. */
    async approve(req) {
      if (STAFF_API()) return ApiService.post(`${EP().STAFF_TICKET_REQUESTS}/${req.id}/approve`);
      const staff = AuthService.user()?.username || "";
      if (req.type === "change") {
        await ApiService.put(`${EP().TICKETS}/${req.ticket_id}`, { visit_date: req.new_visit_date, time_slot: req.new_time_slot });
      } else {
        await ApiService.put(`${EP().TICKETS}/${req.ticket_id}`, { status: "cancelled", refunded_amount: req.refund_amount || 0 });
      }
      return ApiService.put(`${EP().TICKET_REQUESTS}/${req.id}`, { status: "approved", processed_by: staff, processed_at: new Date().toISOString() });
    },

    reject(req, reason) {
      if (STAFF_API()) return ApiService.post(`${EP().STAFF_TICKET_REQUESTS}/${req.id}/reject`, { reason });
      const staff = AuthService.user()?.username || "";
      return ApiService.put(`${EP().TICKET_REQUESTS}/${req.id}`, { status: "rejected", reject_reason: reason, processed_by: staff, processed_at: new Date().toISOString() });
    },
  };
})();
