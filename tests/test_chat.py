import json

from services.ai_service import answer_document_question
from services.evidence_service import validate_chat_evidence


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


test_cases = [
    {
        "language": "en",
        "question": "How much is the monthly rent and when should I pay it?",
        "expected_values": ["8000", "5"],
        "expected_lines": [2]
    },
    {
        "language": "te",
        "question": "అద్దె ఆలస్యంగా చెల్లిస్తే జరిమానా ఎంత?",
        "expected_values": ["500"],
        "expected_lines": [4]
    },
    {
        "language": "en",
        "question": "How much is the rent and what is the late payment penalty?",
        "expected_values": ["8000", "500"],
        "expected_lines": [2, 4]
    }
]


for test in test_cases:

    language = test["language"]
    question = test["question"]

    print(f"\nTesting language: {language}")
    print(f"Question: {question}")

    result = answer_document_question(
        pages,
        question,
        language
    )

    print("\nGenerated response:")
    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))

    # Test 1: Answer found
    assert result["answer_found"] is True
    print("PASS: Answer found")

    # Test 2: Correct language code
    assert result["language"] == language
    print("PASS: Correct language code")

    # Test 3: Non-empty answer
    assert result["answer"].strip()
    print("PASS: Answer generated")

    # Test 4: Expected information
    normalized_answer = result["answer"].replace(",", "")

    for value in test["expected_values"]:
        assert value in normalized_answer, (
            f"Expected value missing: {value}"
        )

    print("PASS: Expected information found")

    # Test 5: Source evidence
    assert result["sources"]
    print("PASS: Source evidence included")

    # Test 6: Evidence validation
    valid, errors = validate_chat_evidence(
        result,
        pages
    )

    assert valid, errors
    print("PASS: Source evidence validated")

    # Test 7: Expected source references
    actual_references = {
        (source["page_number"], source["line_number"])
        for source in result["sources"]
    }

    for line in test["expected_lines"]:
        assert (1, line) in actual_references, (
            f"Expected source line missing: {line}"
        )

    print("PASS: Correct source references")

    # Test 8: Telugu language verification
    if language == "te":

        assert any(
            "\u0C00" <= char <= "\u0C7F"
            for char in result["answer"]
        ), "Answer does not contain Telugu text."

        print("PASS: Telugu answer generated")


print("\nAll multilingual chat tests passed.")