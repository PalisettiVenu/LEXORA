
from io import BytesIO
from unittest.mock import patch

import pymupdf

from PIL import Image

from app import app
from utils.validators import validate_document

from services.document_service import (
    extract_pdf_text,
    extract_document_image
)


app.config["TESTING"] = True

client = app.test_client()


# ----------------------------------------
# Helper functions
# ----------------------------------------

def create_pdf(page_count=1, width=595, height=842):

    with pymupdf.open() as pdf:

        for _ in range(page_count):

            pdf.new_page(
                width=width,
                height=height
            )

        return pdf.tobytes()


def create_image(width=100, height=100):

    with Image.new(
        "RGB",
        (width, height),
        "white"
    ) as image:

        with BytesIO() as buffer:

            image.save(buffer, format="PNG")

            return buffer.getvalue()


def expect_value_error(function, data, expected):

    try:

        function(data)

    except ValueError as error:

        assert expected.lower() in str(error).lower()

    else:

        raise AssertionError(
            "Expected ValueError was not raised."
        )


# ----------------------------------------
# File validation tests
# ----------------------------------------

valid, error = validate_document(
    "sample.exe",
    b"invalid document"
)

assert valid is False

print("PASS: Unsupported file extension rejected")


valid, error = validate_document(
    "sample.pdf",
    b"This is not a PDF"
)

assert valid is False

print("PASS: Invalid PDF content rejected")


valid, error = validate_document(
    "sample.png",
    b"This is not an image"
)

assert valid is False

print("PASS: Invalid image content rejected")


valid, error = validate_document(
    "sample.pdf",
    create_pdf(31)
)

assert valid is False

print("PASS: PDF exceeding 30 pages rejected")


valid, error = validate_document(
    "sample.pdf",
    create_pdf(30)
)

assert valid is True

print("PASS: PDF at page limit accepted")


valid, error = validate_document(
    "sample.png",
    create_image(6001, 10)
)

assert valid is False

print("PASS: Excessive image dimensions rejected")


valid, error = validate_document(
    "sample.png",
    create_image(4000, 3100)
)

assert valid is False

print("PASS: Image exceeding 12 megapixels rejected")


valid, error = validate_document(
    "sample.png",
    create_image()
)

assert valid is True

print("PASS: Normal image accepted")


# ----------------------------------------
# Scanned PDF protection
# ----------------------------------------

with patch(
    "services.document_service.extract_image_text",
    return_value="Sample document text for security testing."
) as mock_vision:

    expect_value_error(
        extract_pdf_text,
        create_pdf(6),
        "scanned pages"
    )

    assert mock_vision.call_count == 5

    print("PASS: Scanned page limit enforced")


with patch(
    "services.document_service.extract_image_text"
) as mock_vision:

    expect_value_error(
        extract_pdf_text,
        create_pdf(
            width=3000,
            height=3000
        ),
        "rendering dimensions"
    )

    mock_vision.assert_not_called()

    print("PASS: Oversized PDF rendering prevented")


# ----------------------------------------
# Extracted text protection
# ----------------------------------------

with patch(
    "services.document_service.extract_image_text",
    return_value="A" * 200001
):

    expect_value_error(
        extract_document_image,
        create_image(),
        "text exceeds"
    )

    print("PASS: Excessive extracted image text rejected")


with patch(
    "services.document_service.extract_image_text",
    return_value="A" * 200001
):

    expect_value_error(
        extract_pdf_text,
        create_pdf(),
        "text exceeds"
    )

    print("PASS: Excessive extracted PDF text rejected")


# ----------------------------------------
# Image content validation through API
# ----------------------------------------

with patch(
    "app.extract_document_image",
    return_value=[{
        "page_number": 1,
        "text": "abc",
        "lines": [{
            "line_number": 1,
            "text": "abc"
        }],
        "needs_vision": False
    }]
):

    response = client.post(
        "/upload",
        data={
            "document": (
                BytesIO(create_image()),
                "sample.png"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400

    print("PASS: Insufficient image text rejected by API")


# ----------------------------------------
# Request size protection
# ----------------------------------------

response = client.post(
    "/upload",
    data={
        "document": (
            BytesIO(b"A" * (10 * 1024 * 1024 + 1)),
            "sample.pdf"
        )
    },
    content_type="multipart/form-data"
)

assert response.status_code == 413

print("PASS: Oversized upload request rejected")


print("\nAll upload security tests passed.")
