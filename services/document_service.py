
import pymupdf

from io import BytesIO
from PIL import Image, ImageOps
from services.ai_service import extract_image_text


MAX_PAGES = 30



def extract_pdf_text(file_data):

    pages = []

    with pymupdf.open(
        stream=file_data,
        filetype="pdf"
    ) as pdf:

        if pdf.page_count > MAX_PAGES:
            raise ValueError(
                f"Documents with more than {MAX_PAGES} pages "
                "are not supported."
            )

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text", sort=True).strip()

            # Scanned page detection
            if not text:

                # Convert PDF page into an image
                pixmap = page.get_pixmap(
                    dpi=150,
                    alpha=False
                )

                image_data = pixmap.tobytes("png")

                # Extract text using Gemini Vision
                text = extract_image_text(
                    image_data,
                    "image/png"
                )

                if text.upper() == "NO_TEXT":
                    text = ""

            # Assign line numbers
            lines = []

            for line in text.splitlines():

                if line.strip():

                    lines.append({
                        "line_number": len(lines) + 1,
                        "text": line.strip()
                    })

            pages.append({
                "page_number": page_number,
                "text": text,
                "lines": lines,
                "needs_vision": not bool(text)
            })

    return pages


def extract_document_image(file_data):

    # Normalize the uploaded image
    with Image.open(BytesIO(file_data)) as image:

        image = ImageOps.exif_transpose(image)
        image = image.convert("RGB")

        buffer = BytesIO()
        image.save(buffer, format="PNG")

        normalized_data = buffer.getvalue()

    # Extract text using Gemini Vision
    text = extract_image_text(
        normalized_data,
        "image/png"
    )

    if not text or text.upper() == "NO_TEXT":
        raise ValueError(
            "No readable document text was found."
        )

    # Assign line numbers
    lines = []

    for line in text.splitlines():

        if line.strip():

            lines.append({
                "line_number": len(lines) + 1,
                "text": line.strip()
            })

    return [{
        "page_number": 1,
        "text": text,
        "lines": lines,
        "needs_vision": False
    }]

