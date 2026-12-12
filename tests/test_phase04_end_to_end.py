import io

import pymupdf

from app import app
from services.evidence_service import (
    validate_analysis_evidence,
    validate_chat_evidence
)


app.config["TESTING"] = True

client = app.test_client()


# Create a temporary PDF in memory

with pymupdf.open() as document:

    page = document.new_page()

    page.insert_text(
        (50, 50),
        "Rental Agreement\n"
        "The tenant must pay Rs. 8000 by the 5th of every month.\n"
        "The tenant must submit identity proof.\n"
        "Late payment will result in a penalty of Rs. 500.\n"
        "The tenant must provide 30 days notice before vacating.",
        fontsize=11
    )

    pdf_bytes = document.tobytes()


# Test 1: Upload document

print("\nTesting document upload")

response = client.post(
    "/upload",
    data={
        "document": (
            io.BytesIO(pdf_bytes),
            "rental_agreement.pdf"
        )
    },
    content_type="multipart/form-data"
)

assert response.status_code == 200, response.get_json()

upload_data = response.get_json()

pages = upload_data["pages"]


assert upload_data["page_count"] == 1
assert pages

print("PASS: PDF uploaded successfully")
print("PASS: Correct page count")
print("PASS: Document text extracted")


# Test 2: Analyze document

print("\nTesting document analysis")

response = client.post(
    "/analyze",
    json={
        "pages": pages,
        "language": "en"
    }
)

assert response.status_code == 200, response.get_json()

analysis = response.get_json()["analysis"]

assert analysis["summary"]
print("PASS: Summary generated")

assert analysis["important_dates"]
print("PASS: Important dates extracted")

assert analysis["amounts"]
print("PASS: Financial amounts extracted")

assert analysis["obligations"]
print("PASS: Obligations extracted")

assert analysis["consequences"]
print("PASS: Consequences extracted")

assert analysis["checklist"]
print("PASS: Action checklist generated")

valid, errors = validate_analysis_evidence(
    analysis,
    pages
)

assert valid, errors

print("PASS: Analysis and checklist evidence validated")


# Test 3: English document chat

print("\nTesting English document chat")

response = client.post(
    "/chat",
    json={
        "pages": pages,
        "question": "How much is the monthly rent?",
        "language": "en"
    }
)

assert response.status_code == 200, response.get_json()

chat = response.get_json()["chat"]

assert chat["answer_found"] is True
assert "8000" in chat["answer"].replace(",", "")
assert chat["language"] == "en"

valid, errors = validate_chat_evidence(chat, pages)

assert valid, errors

print("PASS: English answer generated")
print("PASS: Correct financial information")
print("PASS: Chat evidence validated")

print("Answer:", chat["answer"])


# Test 4: Telugu document chat

print("\nTesting Telugu document chat")

response = client.post(
    "/chat",
    json={
        "pages": pages,
        "question": "అద్దె ఆలస్యంగా చెల్లిస్తే జరిమానా ఎంత?",
        "language": "te"
    }
)

assert response.status_code == 200, response.get_json()

chat = response.get_json()["chat"]

assert chat["answer_found"] is True
assert chat["language"] == "te"
assert "500" in chat["answer"]

assert any(
    "\u0C00" <= char <= "\u0C7F"
    for char in chat["answer"]
)

valid, errors = validate_chat_evidence(chat, pages)

assert valid, errors

print("PASS: Telugu answer generated")
print("PASS: Correct penalty amount")
print("PASS: Telugu chat evidence validated")

print("Answer:", chat["answer"])


# Test 5: Unavailable information

print("\nTesting unavailable information")

response = client.post(
    "/chat",
    json={
        "pages": pages,
        "question": "Are pets allowed?",
        "language": "en"
    }
)

assert response.status_code == 200, response.get_json()

chat = response.get_json()["chat"]

assert chat["answer_found"] is False
assert chat["sources"] == []

print("PASS: Missing information identified")
print("PASS: No fabricated sources")

print("Answer:", chat["answer"])


print("\nAll Phase 04 end-to-end tests passed.")