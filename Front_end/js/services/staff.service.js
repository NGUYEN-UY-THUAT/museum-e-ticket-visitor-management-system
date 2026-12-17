/* Tài khoản cán bộ (bảng users: id, username, password_hash, full_name, email, phone, role, status, last_login).
   Chỉ quản trị viên được gọi các hàm sửa. Không bao giờ trả mật khẩu ra giao diện. */
window.StaffService = (function () {
  // USE_MOCK = false: /manager/users (chỉ quản trị viên)
  const E = () => (API_CONFIG.USE_MOCK ? API_CONFIG.ENDPOINTS.USERS : API_CONFIG.ENDPOINTS.MANAGER_USERS);
  const strip = ({ password: _, ...u }) => ({ status: "active", ...u });

  return {
    async list() {
      return (await ApiService.get(E())).map(strip);
    },
    /** Thêm mới (có password) hoặc cập nhật (không đổi mật khẩu) */
    async save(u) {
      if (!API_CONFIG.USE_MOCK) {
        const { id, username: _n, last_login: _l, created_at: _c, is_active: _a, ...body } = u;
        if (id) return strip(await ApiService.put(`${E()}/${id}`, body));
        return strip(await ApiService.post(E(), { ...body, username: u.username }));
      }
      if (u.id) return strip(await ApiService.put(`${E()}/${u.id}`, u));
      const all = await ApiService.get(E());
      if (all.some((x) => x.username.toLowerCase() === u.username.toLowerCase())) throw new Error("Tên đăng nhập đã tồn tại");
      return strip(await ApiService.post(E(), { ...u, status: "active", last_login: null }));
    },
    setStatus: (id, status) => ApiService.put(`${E()}/${id}`, { status }).then(strip),
    /** Đặt lại mật khẩu tạm; backend gửi mật khẩu mới qua email cán bộ và trả về để quản trị viên báo trực tiếp */
    async resetPassword(id) {
      if (!API_CONFIG.USE_MOCK) return (await ApiService.post(`${E()}/${id}/reset-password`, {})).temp_password || null;
      const temp = "Bt" + Math.random().toString(36).slice(2, 8);
      await ApiService.put(`${E()}/${id}`, { password: temp });
      return temp;
    },
  };
})();
