from copy import deepcopy

from services.evidence_service import (
    validate_analysis_evidence
)


pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "The tenant must pay Rs. 8000 by the 5th of every month."
            }
        ]
    }
]


analysis = {
    "checklist": [
        {
            "action": "Pay the monthly rent of Rs. 8000.",
            "deadline": "5th of every month",
            "priority": "medium",
            "sources": [
                {
                    "page_number": 1,
                    "line_number": 1,
                    "quote": "The tenant must pay Rs. 8000 by the 5th of every month."
                }
            ]
        }
    ]
}


# Test 1: Valid evidence
valid, errors = validate_analysis_evidence(
    analysis, pages
)

assert valid, errors
print("PASS: Valid checklist evidence accepted")


# Test 2: Incorrect quotation
invalid_quote = deepcopy(analysis)

invalid_quote["checklist"][0]["sources"][0]["quote"] = (
    "The tenant must pay Rs. 10000."
)

valid, errors = validate_analysis_evidence(
    invalid_quote, pages
)

assert not valid
print("PASS: Incorrect quotation rejected")


# Test 3: Incorrect line number
invalid_line = deepcopy(analysis)

invalid_line["checklist"][0]["sources"][0]["line_number"] = 99

valid, errors = validate_analysis_evidence(
    invalid_line, pages
)

assert not valid
print("PASS: Incorrect line reference rejected")


# Test 4: Missing source evidence
missing_source = deepcopy(analysis)

missing_source["checklist"][0]["sources"] = []

valid, errors = validate_analysis_evidence(
    missing_source, pages
)

assert not valid
print("PASS: Missing source evidence rejected")


# Test 5: Empty checklist
empty_checklist = {"checklist": []}

valid, errors = validate_analysis_evidence(
    empty_checklist, pages
)

assert valid, errors
print("PASS: Empty checklist accepted")


print("\nAll checklist evidence tests passed.")