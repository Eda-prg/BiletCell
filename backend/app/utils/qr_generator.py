import qrcode
import uuid
import base64
from io import BytesIO

def generate_qr_code(data: str) -> tuple[str, str]:
    """Returns (qr_unique_code, base64_image)"""
    unique_code = str(uuid.uuid4())
    qr_data = f"BILETCELL:{unique_code}:{data}"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="#00A0D2", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    img_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return unique_code, f"data:image/png;base64,{img_base64}"
