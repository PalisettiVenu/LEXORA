from unittest.mock import patch

from app import app
from services.ai_service import UNAVAILABLE_ANSWERS


app.config["TESTING"] = True

client = app.test_client()


pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "The monthly rent is Rs. 8000."
            }
        ]
    }
]


payload = {
    "pages": pages,
    "question": "How much is the rent?",
    "language": "en"
}


mock_answer = {
    "answer": "The monthly rent is Rs. 8000.",
    "answer_found": True,
    "language": "en",
    "sources": [
        {
            "page_number": 1,
            "line_number": 1,
            "quote": "The monthly rent is Rs. 8000."
        }
    ]
}


# Test 1: Successful chat request

with patch(
    "app.answer_document_question",
    return_value=mock_answer
) as mock_service:

    response = client.post("/chat", json=payload)

    assert response.status_code == 200

    data = response.get_json()

    assert data["chat"] == mock_answer

    mock_service.assert_called_once_with(
        pages,
        payload["question"],
        "en"
    )

    print("PASS: Successful chat request")


# Tests 2-11: Invalid requests

invalid_cases = [
    (
    "Invalid document pages type",
    {**payload, "pages": "invalid"}
    ),
    (
        "Missing document pages",
        {"question": "What is the rent?"}
    ),
    (
        "Empty document pages",
        {**payload, "pages": []}
    ),
    (
        "Missing question",
        {"pages": pages}
    ),
    (
        "Empty question",
        {**payload, "question": ""}
    ),
    (
        "Whitespace question",
        {**payload, "question": "   "}
    ),
    (
        "Numeric question",
        {**payload, "question": 123}
    ),
    (
        "Excessive question length",
        {**payload, "question": "a" * 1001}
    ),
    (
        "Unsupported language",
        {**payload, "language": "fr"}
    ),
    (
        "Invalid language type",
        {**payload, "language": []}
    ),
    (
        "Invalid JSON structure",
        ["invalid"]
    )
]


with patch("app.answer_document_question") as mock_service:

    for name, invalid_payload in invalid_cases:

        response = client.post(
            "/chat",
            json=invalid_payload
        )

        assert response.status_code == 400, (
            f"{name}: Expected 400, "
            f"received {response.status_code}"
        )

        assert "error" in response.get_json()

        print(f"PASS: {name}")

    mock_service.assert_not_called()

    print("PASS: Invalid requests do not call AI")


# Test 12: Malformed JSON

with patch("app.answer_document_question") as mock_service:

    response = client.post(
        "/chat",
        data="{invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400

    mock_service.assert_not_called()

    print("PASS: Malformed JSON rejected")


# Test 13: Default language

with patch(
    "app.answer_document_question",
    return_value=mock_answer
) as mock_service:

    response = client.post(
        "/chat",
        json={
            "pages": pages,
            "question": "How much is the rent?"
        }
    )

    assert response.status_code == 200

    mock_service.assert_called_once_with(
        pages,
        "How much is the rent?",
        "en"
    )

    print("PASS: Default English language")


# Test 14: Unavailable answer

unavailable_answer = {
    "answer": UNAVAILABLE_ANSWERS["en"],
    "answer_found": False,
    "language": "en",
    "sources": []
}


with patch(
    "app.answer_document_question",
    return_value=unavailable_answer
):

    response = client.post(
        "/chat",
        json={
            **payload,
            "question": "Are pets allowed?"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["chat"]["answer_found"] is False
    assert data["chat"]["sources"] == []
    assert data["chat"]["answer"] == UNAVAILABLE_ANSWERS["en"]
    print("PASS: Unavailable answer handled")


# Test 15: AI service failure

with patch(
    "app.answer_document_question",
    side_effect=RuntimeError("Simulated AI failure")
):

    response = client.post("/chat", json=payload)

    assert response.status_code == 502

    data = response.get_json()

    assert "error" in data

    assert "Simulated AI failure" not in data["error"]

    print("PASS: AI service failure handled")


# Test 16: Incorrect HTTP method

response = client.get("/chat")

assert response.status_code == 405

print("PASS: Incorrect HTTP method rejected")


print("\nAll chat API tests passed.")