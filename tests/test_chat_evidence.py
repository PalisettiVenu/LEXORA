from copy import deepcopy

from services.evidence_service import validate_chat_evidence


pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "The tenant must pay Rs. 8000 every month."
            }
        ]
    }
]


response = {
    "answer": "The monthly rent is Rs. 8000.",
    "answer_found": True,
    "language": "en",
    "sources": [
        {
            "page_number": 1,
            "line_number": 1,
            "quote": "The tenant must pay Rs. 8000 every month."
        }
    ]
}


# Test 1: Valid answer
valid, errors = validate_chat_evidence(response, pages)

assert valid, errors
print("PASS: Valid chat evidence accepted")


# Test 2: Missing sources
invalid = deepcopy(response)
invalid["sources"] = []

valid, errors = validate_chat_evidence(invalid, pages)

assert not valid
print("PASS: Missing evidence rejected")


# Test 3: Incorrect quotation
invalid = deepcopy(response)
invalid["sources"][0]["quote"] = "The rent is Rs. 10000."

valid, errors = validate_chat_evidence(invalid, pages)

assert not valid
print("PASS: Incorrect quotation rejected")


# Test 4: Incorrect page number
invalid = deepcopy(response)
invalid["sources"][0]["page_number"] = 99

valid, errors = validate_chat_evidence(invalid, pages)

assert not valid
print("PASS: Incorrect page number rejected")


# Test 5: Incorrect line number
invalid = deepcopy(response)
invalid["sources"][0]["line_number"] = 99

valid, errors = validate_chat_evidence(invalid, pages)

assert not valid
print("PASS: Incorrect line number rejected")


# Test 6: Unavailable answer
unavailable = {
    "answer": "This information is not available in the document.",
    "answer_found": False,
    "language": "en",
    "sources": []
}

valid, errors = validate_chat_evidence(unavailable, pages)

assert valid, errors
print("PASS: Unavailable answer accepted")


# Test 7: Unavailable answer with sources
invalid = deepcopy(response)
invalid["answer_found"] = False

valid, errors = validate_chat_evidence(invalid, pages)

assert not valid
print("PASS: Unavailable answer with sources rejected")


# Test 8: Empty answer
invalid = deepcopy(response)
invalid["answer"] = " "

valid, errors = validate_chat_evidence(invalid, pages)

assert not valid
print("PASS: Empty answer rejected")


print("\nAll chat evidence tests passed.")