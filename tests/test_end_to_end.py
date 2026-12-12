from io import BytesIO

import pymupdf

from app import app
from services.evidence_service import validate_analysis_evidence


client = app.test_client()


# Create a sample PDF in memory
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
        fontsize=12
    )

    pdf_data = pdf.tobytes()


# Step 1: Upload the document

upload_response = client.post(
    "/upload",
    data={
        "document": (
            BytesIO(pdf_data),
            "rental_agreement.pdf"
        )
    },
    content_type="multipart/form-data"
)

assert upload_response.status_code == 200, (
    upload_response.get_json()
)

print("PASS: PDF uploaded successfully")


# Step 2: Verify extracted content

upload_data = upload_response.get_json()

pages = upload_data["pages"]

assert upload_data["page_count"] == 1

print("PASS: Correct page count")

assert pages[0]["lines"]

print("PASS: Document lines extracted")

assert "8000" in pages[0]["text"]

print("PASS: Original document text preserved")


# Step 3: Analyze the extracted document

analysis_response = client.post(
    "/analyze",
    json={
        "pages": pages,
        "language": "en"
    }
)

assert analysis_response.status_code == 200, (
    analysis_response.get_json()
)

print("PASS: Document analyzed successfully")


# Step 4: Verify analysis results

analysis = analysis_response.get_json()["analysis"]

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


# Step 5: Verify source evidence

valid, errors = validate_analysis_evidence(
    analysis,
    pages
)

assert valid, errors

print("PASS: Source evidence validated")


print("\nEnd-to-end PDF test passed successfully.")