from services.evidence_service import (
    build_source_index,
    validate_source,
    validate_analysis_evidence
)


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
            }
        ]
    }
]


source_index = build_source_index(pages)


test_cases = [
    (
        "Correct source",
        {
            "page_number": 1,
            "line_number": 2,
            "quote": "Monthly rent is Rs. 8000."
        },
        True
    ),
    (
        "Incorrect quotation",
        {
            "page_number": 1,
            "line_number": 2,
            "quote": "Monthly rent is Rs. 15000."
        },
        False
    ),
    (
        "Invalid page number",
        {
            "page_number": 5,
            "line_number": 2,
            "quote": "Monthly rent is Rs. 8000."
        },
        False
    ),
    (
        "Invalid line number",
        {
            "page_number": 1,
            "line_number": 99,
            "quote": "Monthly rent is Rs. 8000."
        },
        False
    ),
    (
        "Empty quotation",
        {
            "page_number": 1,
            "line_number": 2,
            "quote": ""
        },
        False
    )
]


for name, source, expected in test_cases:

    result = validate_source(source, source_index)

    assert result == expected, f"FAILED: {name}"

    print(f"PASS: {name}")


analysis = {
    "summary": [
        {
            "explanation": "The monthly rent is Rs. 8000.",
            "sources": []
        }
    ]
}

valid, errors = validate_analysis_evidence(
    analysis,
    pages
)

assert not valid
assert errors

print("PASS: Missing source evidence")

print("\nAll evidence validation tests passed.")