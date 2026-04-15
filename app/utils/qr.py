import os
import qrcode
from qrcode.image.styledpil import StyledPilImage
from PIL import Image, ImageDraw, ImageFont


def generate_qr(item, base_url: str, qr_folder: str) -> str:
    """
    Generate a QR code PNG that links to the item's public detail page.
    Returns the absolute file path of the saved PNG.
    """
    url = f"{base_url.rstrip('/')}/items/{item.slug}"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color='black', back_color='white').convert('RGB')

    # Add a label strip at the bottom
    qr_w, qr_h = img.size
    label_h = 40
    total_h = qr_h + label_h

    canvas = Image.new('RGB', (qr_w, total_h), 'white')
    canvas.paste(img, (0, 0))

    draw = ImageDraw.Draw(canvas)
    # Try to use a truetype font; fall back to default
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except Exception:
        font = ImageFont.load_default()

    label = item.name[:40]
    bbox  = draw.textbbox((0, 0), label, font=font)
    text_w = bbox[2] - bbox[0]
    text_x = (qr_w - text_w) // 2
    draw.text((text_x, qr_h + 8), label, fill='black', font=font)

    os.makedirs(qr_folder, exist_ok=True)
    filename  = f'qr-{item.slug}.png'
    save_path = os.path.join(qr_folder, filename)
    canvas.save(save_path)
    return save_path
