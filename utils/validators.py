import re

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


def validate_document_content(pages):

    if not pages:
        return False, "The document contains no pages."

    full_text = "\n".join(
        page.get("text", "") for page in pages
    )

    # Remove unreadable text markers
    full_text = re.sub(
        r"\[UNREADABLE\]|\bNO_TEXT\b",
        "",
        full_text,
        flags=re.IGNORECASE
    ).strip()

    if not full_text:
        return False, "No readable document text was found."

    # Count meaningful characters
    readable_characters = sum(
        char.isalnum() for char in full_text
    )

    if readable_characters < 20:
        return False, (
            "The document does not contain enough readable text."
        )

    return True, None

def validate_analysis_input(pages):

    if not isinstance(pages, list) or not pages:
        return False, "Document pages are required."

    if len(pages) > 30:
        return False, "Documents cannot exceed 30 pages."

    total_characters = 0
    seen_pages = set()

    for page in pages:

        if not isinstance(page, dict):
            return False, "Invalid page structure."

        page_number = page.get("page_number")
        lines = page.get("lines")

        if type(page_number) is not int or page_number < 1:
            return False, "Invalid page number."

        if page_number in seen_pages:
            return False, "Duplicate page number."

        seen_pages.add(page_number)

        if not isinstance(lines, list):
            return False, "Invalid document lines."

        seen_lines = set()

        for line in lines:

            if not isinstance(line, dict):
                return False, "Invalid line structure."

            line_number = line.get("line_number")
            text = line.get("text")

            if type(line_number) is not int or line_number < 1:
                return False, "Invalid line number."

            if line_number in seen_lines:
                return False, "Duplicate line number."

            seen_lines.add(line_number)

            if not isinstance(text, str) or not text.strip():
                return False, "Invalid line text."

            if "\n" in text or "\r" in text:
                return False, "Each line must contain single-line text."

            total_characters += len(text)

            if total_characters > 200000:
                return False, "Document text exceeds the supported limit."

    if total_characters == 0:
        return False, "No readable document text was found."

    return True, ""

MAX_QUESTION_LENGTH = 1000


def validate_chat_question(question):

    if not isinstance(question, str):
        return False, "Question must be a string."

    question = question.strip()

    if not question:
        return False, "A question is required."

    if len(question) > MAX_QUESTION_LENGTH:
        return False, (
            f"Question must not exceed "
            f"{MAX_QUESTION_LENGTH} characters."
        )

    return True, ""