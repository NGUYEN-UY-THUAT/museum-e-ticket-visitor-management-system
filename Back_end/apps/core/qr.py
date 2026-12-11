"""Sinh ảnh mã QR (PNG hoặc SVG) cho vé điện tử và mã đăng ký sự kiện.
Nội dung QR là mã vé (ví dụ TK7A1X9QZ2): trang soát vé của cán bộ quét và gửi mã này lên server."""
import io

import qrcode
import qrcode.image.svg


def make_qr(content, fmt="png", box_size=10):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=box_size, border=2)
    qr.add_data(content)
    qr.make(fit=True)
    buf = io.BytesIO()
    if fmt == "svg":
        qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(buf)
        return buf.getvalue(), "image/svg+xml"
    qr.make_image(fill_color="black", back_color="white").save(buf, format="PNG")
    return buf.getvalue(), "image/png"
