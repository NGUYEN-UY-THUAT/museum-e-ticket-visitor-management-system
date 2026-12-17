/* Cấu hình kết nối API backend (MySQL phía server). */
window.API_CONFIG = {
  BASE_URL: "http://localhost:8000/api",
  TIMEOUT: 15000,
  // false: gọi backend Django (chạy `python manage.py runserver` trong Back_end trước khi mở web)
  // true : dùng dữ liệu giả lưu trong localStorage để chạy thử giao diện khi không có backend
  USE_MOCK: false,
  ENDPOINTS: {
    LOGIN: "/auth/login",
    ME: "/auth/me",
    TICKET_TYPES: "/ticket-types",
    TICKETS: "/tickets",
    CHECKIN: "/checkins",
    EVENTS: "/events",
    REGISTRATIONS: "/event-registrations",
    GROUPS: "/groups",
    SURVEYS: "/surveys",
    STATISTICS: "/statistics",
    SETTINGS: "/settings",
    MUSEUMS: "/museums", // GET ?keyword=&city=&type=&sort=&openNow=&lat=&lng=&page=&pageSize=
    MUSEUM_STATS: "/museums/stats", // GET -> { partnerCount }
    // Tài khoản khách tham quan (khác tài khoản cán bộ ở /auth)
    CUSTOMERS: "/customers",
    CUSTOMER_REGISTER: "/customers/register", // POST {full_name,email,phone,password}
    CUSTOMER_LOGIN: "/customers/login", // POST {account,password} -> {token,customer}
    CUSTOMER_FORGOT: "/customers/forgot-password", // POST {email} -> gửi OTP qua email
    CUSTOMER_RESET: "/customers/reset-password", // POST {email,otp,password}
    CUSTOMER_GOOGLE: "/customers/google", // POST {id_token} (Google Identity Services) -> {token,customer}
    TICKET_REQUESTS: "/ticket-requests", // Yêu cầu đổi giờ / hủy vé / hoàn tiền
    CONTACT_MESSAGES: "/contact-messages", // Tin nhắn từ trang Liên hệ
    // Khu vực quản trị
    USERS: "/users", // Tài khoản cán bộ (GET/POST/PUT; PUT /users/:id/reset-password)
    TIME_SLOTS: "/time-slots", // GET ?museum_id=&from=&to= -> sức chứa từng khung giờ; PUT/POST lưu điều chỉnh
    SURVEY_CONFIG: "/survey-config", // GET/PUT nội dung câu hỏi khảo sát
    // Cán bộ tại cổng và quầy (cần token cán bộ từ /auth/login; chỉ dùng khi USE_MOCK = false)
    STAFF_TICKETS: "/staff/tickets", // GET ?status=&date=&keyword= ; POST bán vé tại quầy ; POST /:code/pay | /:code/change | /:code/cancel
    STAFF_CHECKINS: "/staff/checkins", // POST {code, gate} quét QR -> {ok, result, message, ticket} ; GET ?date=&gate=&result=
    STAFF_GROUPS: "/staff/groups", // GET ?status=&date=&keyword= ; PUT /:id ; POST /:id/approve | /:id/reject {reason} | /:id/checkin
    STAFF_EVENT_REGISTRATIONS: "/staff/event-registrations", // GET ?event_id=&keyword= ; POST /:id/undo-checkin
    STAFF_EVENT_CHECKINS: "/staff/event-checkins", // POST {code, event_id} -> {ok, result, message, registration}
    // Khu quản lý (token cán bộ vai trò manager hoặc admin; /manager/users chỉ admin) — Back_end/MANAGER_API.md
    MANAGER_MUSEUMS: "/manager/museums",
    MANAGER_TICKET_TYPES: "/manager/ticket-types",
    MANAGER_TIME_SLOTS: "/manager/time-slots",
    MANAGER_EVENTS: "/manager/events",
    MANAGER_REGISTRATIONS: "/manager/event-registrations",
    MANAGER_STATISTICS: "/manager/statistics",
    MANAGER_SURVEYS: "/manager/surveys",
    MANAGER_SURVEY_CONFIG: "/manager/survey-config",
    MANAGER_SETTINGS: "/manager/settings",
    MANAGER_USERS: "/manager/users",
    STAFF_TICKET_REQUESTS: "/staff/ticket-requests", // GET ?status=&type= ; POST /:id/approve | /:id/reject {reason}
  },
};
