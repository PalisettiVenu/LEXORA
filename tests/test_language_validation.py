from copy import deepcopy

from utils.validators import validate_analysis_language


analysis = {
    "document_type": "అద్దె ఒప్పందం",
    "language": "te",
    "summary": [
        {
            "explanation": "ప్రతి నెలా అద్దె చెల్లించాలి."
        }
    ],
    "important_dates": [
        {
            "date": "5th of every month",
            "explanation": "అద్దె చెల్లించాల్సిన తేదీ."
        }
    ],
    "amounts": [
        {
            "amount": "Rs. 8000",
            "explanation": "నెలవారీ అద్దె మొత్తం."
        }
    ],
    "obligations": [
        {
            "title": "అద్దె చెల్లింపు",
            "explanation": "సమయానికి అద్దె చెల్లించాలి."
        }
    ],
    "consequences": [],
    "warnings": [],
    "checklist": [
        {
            "action": "రూ. 8000 అద్దె చెల్లించండి.",
            "deadline": "5th of every month",
            "priority": "high",
            "sources": [
                {
                    "page_number": 1,
                    "line_number": 2,
                    "quote": "The tenant must pay Rs. 8000."
                }
            ]
        }
    ]
}


# Test 1: Valid Telugu analysis
valid, errors = validate_analysis_language(
    analysis, "te"
)

assert valid, errors
print("PASS: Valid Telugu analysis")


# Test 2: English checklist action
invalid = deepcopy(analysis)
invalid["checklist"][0]["action"] = "Pay monthly rent."

valid, errors = validate_analysis_language(
    invalid, "te"
)

assert not valid
assert any("checklist[0].action" in e for e in errors)
print("PASS: English checklist action rejected")


# Test 3: English summary
invalid = deepcopy(analysis)
invalid["summary"][0]["explanation"] = "Pay rent monthly."

valid, errors = validate_analysis_language(
    invalid, "te"
)

assert not valid
print("PASS: English summary rejected")


# Test 4: English document type
invalid = deepcopy(analysis)
invalid["document_type"] = "Rental Agreement"

valid, errors = validate_analysis_language(
    invalid, "te"
)

assert not valid
print("PASS: English document type rejected")


# Test 5: English finding title
invalid = deepcopy(analysis)
invalid["obligations"][0]["title"] = "Rent Payment"

valid, errors = validate_analysis_language(
    invalid, "te"
)

assert not valid
print("PASS: English finding title rejected")


# Test 6: Empty action
invalid = deepcopy(analysis)
invalid["checklist"][0]["action"] = ""

valid, errors = validate_analysis_language(
    invalid, "te"
)

assert not valid
print("PASS: Empty action rejected")


# Test 7: Empty checklist
valid_analysis = deepcopy(analysis)
valid_analysis["checklist"] = []

valid, errors = validate_analysis_language(
    valid_analysis, "te"
)

assert valid, errors
print("PASS: Empty checklist accepted")


# Test 8: English source quotations preserved
valid, errors = validate_analysis_language(
    analysis, "te"
)

assert valid, errors
print("PASS: Original English quotations accepted")


# Test 9: English language bypass
valid, errors = validate_analysis_language(
    {"document_type": "Rental Agreement"}, "en"
)

assert valid, errors
print("PASS: English output bypasses Telugu validation")


# Test 10: Unsupported language
valid, errors = validate_analysis_language(
    analysis, "fr"
)

assert not valid
print("PASS: Unsupported language rejected")


print("\nAll language validation tests passed.")