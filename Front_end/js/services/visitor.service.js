/* Quản lý đoàn khách. USE_MOCK = false + cán bộ đã đăng nhập: gọi API /staff/groups (Back_end/apps/staff);
   trang khách (đặt vé đoàn) vẫn dùng POST /groups công khai. */
window.VisitorService = (function () {
  const EP = () => API_CONFIG.ENDPOINTS;
  const staffApi = () => !API_CONFIG.USE_MOCK && !!localStorage.getItem(APP_CONFIG.TOKEN_KEY);
  return {
    list: (filter = {}) => ApiService.get(staffApi() ? EP().STAFF_GROUPS : EP().GROUPS, filter),
    get: (id) => ApiService.get(`${staffApi() ? EP().STAFF_GROUPS : EP().GROUPS}/${id}`),
    save(g) {
      if (!g.id) return ApiService.post(EP().GROUPS, { ...g, status: "pending" });
      if (!staffApi()) return ApiService.put(`${EP().GROUPS}/${g.id}`, g);
      const { id, status, ...data } = g;
      return ApiService.put(`${EP().STAFF_GROUPS}/${id}`, data);
    },
    /** status: approved | rejected (cần lý do) | visited (đoàn đã vào cổng) */
    setStatus(id, status, reason = "") {
      if (!staffApi()) return ApiService.put(`${EP().GROUPS}/${id}`, { status, ...(reason ? { staff_note: reason } : {}) });
      const action = { approved: "approve", rejected: "reject", visited: "checkin" }[status];
      if (!action) return Promise.reject(new Error("Trạng thái không hợp lệ"));
      return ApiService.post(`${EP().STAFF_GROUPS}/${id}/${action}`, status === "rejected" ? { reason } : {});
    },
    remove: (id) => ApiService.delete(`${EP().GROUPS}/${id}`),
  };
})();
