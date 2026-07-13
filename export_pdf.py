import os

from reportlab.platypus import SimpleDocTemplate, Paragraph, Image as PDFImage, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from xml.sax.saxutils import escape
from PIL import Image as PILImage

from storage import load_database
from encryption import decrypt


def export_notes(username):

    file_name = f"{username}_notes.pdf"

    document = SimpleDocTemplate(file_name)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(f"<b>Privacy Vault</b>", styles["Heading1"])
    )

    elements.append(
        Paragraph(f"User: {escape(username)}", styles["Heading2"])
    )

    data = load_database()

    for item in data:

        if item["user"] != username:
            continue

        if item.get("deleted"):
            continue

        favorite = "⭐ " if item["favorite"] else ""

        elements.append(
            Paragraph(
                f"<b>{favorite}ID {item['id']}</b>",
                styles["Heading3"]
            )
        )

        elements.append(
            Paragraph(
                f"Date: {escape(item['date'])}",
                styles["BodyText"]
            )
        )

        if item.get("lock_password"):

            elements.append(
                Paragraph(
                    "🔒 [This note is locked and was not exported]",
                    styles["BodyText"]
                )
            )

            elements.append(
                Paragraph("<br/>", styles["BodyText"])
            )

            continue

        note = escape(decrypt(item["note"]))

        elements.append(
            Paragraph(
                note,
                styles["BodyText"]
            )
        )

        image_path = item.get("image")

        if image_path and os.path.exists(image_path):

            try:
                with PILImage.open(image_path) as pil_image:
                    original_width, original_height = pil_image.size

                max_width = 3 * inch
                scale = min(max_width / original_width, 1)

                elements.append(Spacer(1, 8))
                elements.append(
                    PDFImage(
                        image_path,
                        width=original_width * scale,
                        height=original_height * scale
                    )
                )

            except Exception:
                pass

        elements.append(
            Paragraph("<br/>", styles["BodyText"])
        )

    document.build(elements)

    return file_name