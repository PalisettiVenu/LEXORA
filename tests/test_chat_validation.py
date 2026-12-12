from utils.validators import (
    validate_chat_question,
    MAX_QUESTION_LENGTH
)


test_cases = [
    ("Valid English question", "What is the rent?", True),

    ("Valid Telugu question", "అద్దె ఎంత?", True),

    ("Empty question", "", False),

    ("Whitespace question", "   ", False),

    ("Missing question", None, False),

    ("Numeric question", 12345, False),

    ("List question", ["What is the rent?"], False),

    ("Dictionary question", {"question": "Rent?"}, False),

    ("Maximum length question", "a" * MAX_QUESTION_LENGTH, True),

    ("Excessive question length", "a" * (MAX_QUESTION_LENGTH + 1), False),

    ("Question with surrounding spaces", "  What is the rent?  ", True)
]


for name, question, expected in test_cases:

    valid, message = validate_chat_question(question)

    assert valid == expected, (
        f"{name} failed: {message}"
    )

    if not valid:
        assert message.strip()

    print(f"PASS: {name}")


print("\nAll chat question validation tests passed.")