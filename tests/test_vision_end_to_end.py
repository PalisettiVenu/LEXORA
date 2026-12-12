from io import BytesIO

import pymupdf

from app import app
from services.evidence_service import validate_analysis_evidence


client = app.test_client()


# Create a sample document
with pymupdf.open() as pdf:

    page = pdf.new_page()

    page.insert_text(
        (50, 50),
        "Residential Rental Agreement\n"
        "Monthly rent is Rs. 8000.\n"
        "Rent must be paid by the 5th of every month.\n"
        "A late payment fee of Rs. 500 shall apply.\n"
        "The tenant must pay a security deposit of Rs. 20000.\n"
        "The agreement expires on 31 December 2027.",
        fontsize=14
    )

    # Convert document into an image
    pixmap = page.get_pixmap(dpi=200)
    image_data = pixmap.tobytes("png")


# Create a scanned PDF containing only the image
with pymupdf.open() as scanned_pdf:

    page = scanned_pdf.new_page()

    page.insert_image(
        page.rect,
        stream=image_data
    )

    scanned_pdf_data = scanned_pdf.tobytes(
    garbage=4,
    deflate=True
    )

print(f"Image size: {len(image_data) / (1024 ** 2):.2f} MB")

print(
    f"Scanned PDF size: "
    f"{len(scanned_pdf_data) / (1024 ** 2):.2f} MB"
)


test_documents = [
    ("Image", "rental_agreement.png", image_data),
    ("Scanned PDF", "scanned_agreement.pdf", scanned_pdf_data)
]


for name, filename, file_data in test_documents:

    print(f"\nTesting: {name}")

    # Upload and extract text
    upload_response = client.post(
        "/upload",
        data={
            "document": (
                BytesIO(file_data),
                filename
            )
        },
        content_type="multipart/form-data"
    )

    assert upload_response.status_code == 200, (
        upload_response.get_json()
    )

    print("PASS: Document uploaded")

    pages = upload_response.get_json()["pages"]

    assert len(pages) == 1

    print("PASS: Correct page count")

    assert pages[0]["lines"]

    print("PASS: Text extracted using Gemini Vision")

    assert "8000" in pages[0]["text"].replace(",", "")

    print("PASS: Expected document content found")

    # Analyze extracted document in Telugu
    analysis_response = client.post(
        "/analyze",
        json={
            "pages": pages,
            "language": "te"
        }
    )

    assert analysis_response.status_code == 200, (
        analysis_response.get_json()
    )

    print("PASS: Document analyzed")

    analysis = analysis_response.get_json()["analysis"]

    assert analysis["language"] == "te"

    print("PASS: Correct language code")

    assert analysis["summary"]

    print("PASS: Summary generated")

    assert len(analysis["important_dates"]) >= 2

    print("PASS: Important dates extracted")

    assert len(analysis["amounts"]) >= 3

    print("PASS: Financial amounts extracted")

    assert analysis["obligations"]

    print("PASS: Obligations extracted")

    assert analysis["consequences"]

    print("PASS: Consequences extracted")

    valid, errors = validate_analysis_evidence(
        analysis,
        pages
    )

    assert valid, errors

    print("PASS: Source evidence validated")


print("\nAll Vision end-to-end tests passed.")