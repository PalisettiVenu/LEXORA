import json

from services.ai_service import analyze_document
from services.evidence_service import validate_analysis_evidence


pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "Rental Agreement"
            },
            {
                "line_number": 2,
                "text": "The tenant must pay Rs. 8000 by the 5th of every month."
            },
            {
                "line_number": 3,
                "text": "The tenant must submit identity proof."
            },
            {
                "line_number": 4,
                "text": "Late payment will result in a penalty of Rs. 500."
            },
            {
                "line_number": 5,
                "text": "The tenant must provide 30 days notice before vacating."
            }
        ]
    }
]


for language in ["te"]:

    print(f"\nTesting language: {language}")

    analysis = analyze_document(pages, language)

    checklist = analysis["checklist"]

    # Test 1: Language
    assert analysis["language"] == language
    print("PASS: Correct language code")

    # Test 2: Checklist generation
    assert len(checklist) > 0
    print("PASS: Checklist generated")

    # Test 3: Checklist fields
    for item in checklist:

        assert item["action"].strip()

        assert item["priority"] in [
            "high", "medium", "low"
        ]

        assert item["sources"]

    print("PASS: Valid checklist structure")

    # Test 4: Deadline extraction
    assert any(
        item["deadline"] is not None
        for item in checklist
    )

    print("PASS: Deadlines extracted")

    # Test 5: Missing deadline
    assert any(
        item["deadline"] is None
        for item in checklist
    )

    print("PASS: Missing deadline handled")

    # Test 6: Source evidence
    valid, errors = validate_analysis_evidence(
        analysis,
        pages
    )

    assert valid, errors
    print("PASS: Source evidence validated")


    # Test 7: Telugu text
    if language == "te":

        print("\nChecking Telugu actions:")

        for item in checklist:

            action = item["action"]

            has_telugu = any(
                "\u0C00" <= char <= "\u0C7F"
                for char in action
            )

            print(f"Action: {action}")
            print(f"Contains Telugu: {has_telugu}")

        assert all(
            any(
                "\u0C00" <= char <= "\u0C7F"
                for char in item["action"]
            )
            for item in checklist
        ), "One or more checklist actions are not in Telugu."

        print("PASS: Telugu checklist generated")

    # Display generated checklist
    print("\nGenerated checklist:")

    print(
        json.dumps(
            checklist,
            indent=4,
            ensure_ascii=False
        )
    )


print("\nAll checklist generation tests passed.")