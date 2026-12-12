import json

from app import app
from services.evidence_service import validate_analysis_evidence


client = app.test_client()


pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "Residential Rental Agreement"
            },
            {
                "line_number": 2,
                "text": "Monthly rent is Rs. 8000."
            },
            {
                "line_number": 3,
                "text": "Rent must be paid by the 5th of every month."
            },
            {
                "line_number": 4,
                "text": "A late payment fee of Rs. 500 shall apply."
            },
            {
                "line_number": 5,
                "text": "The tenant must pay a security deposit of Rs. 20000."
            },
            {
                "line_number": 6,
                "text": "The agreement expires on 31 December 2027."
            }
        ]
    }
]


required_fields = [
    "document_type",
    "language",
    "summary",
    "important_dates",
    "amounts",
    "obligations",
    "consequences",
    "warnings",
    "checklist"
]


for language in ["en", "te"]:

    print(f"\nTesting language: {language}")

    response = client.post(
        "/analyze",
        json={
            "pages": pages,
            "language": language
        }
    )

    data = response.get_json()

    assert response.status_code == 200, (
        f"Analysis failed: {data}"
    )

    print("PASS: HTTP status 200")

    assert "analysis" in data

    analysis = data["analysis"]

    assert all(
        field in analysis
        for field in required_fields
    )

    print("PASS: Required response fields")

    assert analysis["language"] == language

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

    assert analysis["checklist"]

    print("PASS: Action checklist generated")

    for item in analysis["checklist"]:

        assert item["action"].strip()

        assert "deadline" in item

        assert item["priority"] in [
            "high",
            "medium",
            "low"
        ]

        assert item["sources"]

        print("PASS: Checklist structure validated")
        valid, errors = validate_analysis_evidence(
            analysis,
            pages
        )

        assert valid, errors

        print("PASS: Source evidence validated")


    print("\nAll successful API integration tests passed.")