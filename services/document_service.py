
import math

import pymupdf

from io import BytesIO
from PIL import Image, ImageOps

from services.ai_service import extract_image_text

from utils.validators import (
    MAX_PDF_PAGES,
    MAX_IMAGE_PIXELS,
    MAX_IMAGE_DIMENSION
)


# ----------------------------------------
# Document processing limits
# ----------------------------------------

MAX_PAGES = MAX_PDF_PAGES
MAX_SCANNED_PAGES = 5
MAX_TEXT_CHARACTERS = 200_000
PDF_RENDER_DPI = 150


# ----------------------------------------
# PDF text extraction
# ----------------------------------------

def extract_pdf_text(file_data):

    pages = []
    scanned_pages = 0
    total_characters = 0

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

                scanned_pages += 1

                if scanned_pages > MAX_SCANNED_PAGES:
                    raise ValueError(
                        f"Documents cannot contain more than "
                        f"{MAX_SCANNED_PAGES} scanned pages."
                    )

                # Calculate rendering dimensions before allocation
                scale = PDF_RENDER_DPI / 72

                width = math.ceil(page.rect.width * scale)
                height = math.ceil(page.rect.height * scale)

                if (
                    width <= 0
                    or height <= 0
                    or width > MAX_IMAGE_DIMENSION
                    or height > MAX_IMAGE_DIMENSION
                    or width * height > MAX_IMAGE_PIXELS
                ):
                    raise ValueError(
                        "A scanned PDF page exceeds the "
                        "supported rendering dimensions."
                    )

                # Convert scanned page into an image
                pixmap = page.get_pixmap(
                    dpi=PDF_RENDER_DPI,
                    alpha=False
                )

                image_data = pixmap.tobytes("png")

                # Release the rendered pixel buffer
                del pixmap

                # Extract text using Gemini Vision
                text = extract_image_text(
                    image_data,
                    "image/png"
                )

                del image_data

                if text.upper() == "NO_TEXT":
                    text = ""

            # Restrict accumulated document text
            total_characters += len(text)

            if total_characters > MAX_TEXT_CHARACTERS:
                raise ValueError(
                    "Document text exceeds the supported limit."
                )

            # Assign source line numbers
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


# ----------------------------------------
# Image text extraction
# ----------------------------------------

def extract_document_image(file_data):

    # Normalize the uploaded image
    with Image.open(BytesIO(file_data)) as image:

        width, height = image.size

        if (
            width > MAX_IMAGE_DIMENSION
            or height > MAX_IMAGE_DIMENSION
            or width * height > MAX_IMAGE_PIXELS
        ):
            raise ValueError(
                "Image dimensions exceed the supported limit."
            )

        image = ImageOps.exif_transpose(image)
        image = image.convert("RGB")

        with BytesIO() as buffer:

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

    if len(text) > MAX_TEXT_CHARACTERS:
        raise ValueError(
            "Document text exceeds the supported limit."
        )

    # Assign source line numbers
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
