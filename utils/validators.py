
from pathlib import Path
from io import BytesIO

import pymupdf
from PIL import Image


ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE = 10 * 1024 * 1024


def validate_document(filename, file_data):

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Unsupported file format. Upload a PDF, JPG or PNG."

    if not file_data:
        return False, "The uploaded file is empty."

    if len(file_data) > MAX_FILE_SIZE:
        return False, "File size exceeds 10 MB."

    try:

        if extension == ".pdf":

            with pymupdf.open(
                stream=file_data,
                filetype="pdf"
            ) as pdf:

                if not pdf.is_pdf:
                    return False, "Invalid PDF document."

                if pdf.needs_pass:
                    return False, "Password-protected PDFs are not supported."

                if pdf.page_count == 0:
                    return False, "The PDF contains no pages."

        else:

            with Image.open(BytesIO(file_data)) as image:

                expected_format = (
                    "PNG" if extension == ".png" else "JPEG"
                )

                if image.format != expected_format:
                    return False, "Image content does not match its extension."

                image.verify()

    except Exception:
        return False, "The document is invalid or corrupted."

    return True, "Document validation successful."
