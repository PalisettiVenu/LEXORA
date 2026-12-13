import json

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch, MagicMock

from services.ai_service import analyze_document


pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "The tenant must pay Rs. 8000."
            }
        ]
    }
]


source = {
    "page_number": 1,
    "line_number": 1,
    "quote": "The tenant must pay Rs. 8000."
}


valid_analysis = {
    "document_type": "అద్దె ఒప్పందం",
    "language": "te",
    "summary": [
        {
            "explanation": "రూ. 8000 అద్దె చెల్లించాలి.",
            "sources": [source]
        }
    ],
    "important_dates": [],
    "amounts": [],
    "obligations": [],
    "consequences": [],
    "warnings": [],
    "checklist": [
        {
            "action": "రూ. 8000 అద్దె చెల్లించండి.",
            "deadline": None,
            "priority": "high",
            "sources": [source]
        }
    ]
}


invalid_analysis = deepcopy(valid_analysis)

invalid_analysis["checklist"][0]["action"] = (
    "Pay Rs. 8000 rent."
)


def mock_response(analysis):

    return SimpleNamespace(
        text=json.dumps(
            analysis,
            ensure_ascii=False
        )
    )


def create_mock_client(responses):

    client = MagicMock()

    client.models.generate_content.side_effect = responses

    context = MagicMock()
    context.__enter__.return_value = client

    return client, context


# Test 1: Valid response on first attempt

client, context = create_mock_client([
    mock_response(valid_analysis)
])

with patch(
    "services.ai_service.get_gemini_client",
    return_value=context
):

    result = analyze_document(pages, "te")

    assert result["language"] == "te"

    assert client.models.generate_content.call_count == 1

print("PASS: Valid response accepted without retry")


# Test 2: Invalid response followed by valid response

client, context = create_mock_client([
    mock_response(invalid_analysis),
    mock_response(valid_analysis)
])

with patch(
    "services.ai_service.get_gemini_client",
    return_value=context
):

    result = analyze_document(pages, "te")

    assert result["checklist"][0]["action"] == (
        valid_analysis["checklist"][0]["action"]
    )

    assert client.models.generate_content.call_count == 2

    retry_prompt = (
        client.models.generate_content
        .call_args_list[1].kwargs["contents"]
    )

    assert "LANGUAGE CORRECTION REQUIRED" in retry_prompt

print("PASS: Invalid language corrected on retry")


# Test 3: Both attempts return incorrect language

client, context = create_mock_client([
    mock_response(invalid_analysis),
    mock_response(invalid_analysis)
])

with patch(
    "services.ai_service.get_gemini_client",
    return_value=context
):

    try:

        analyze_document(pages, "te")

    except ValueError as error:

        assert "AI language validation failed" in str(error)

    else:

        raise AssertionError(
            "Invalid language should have been rejected."
        )

    assert client.models.generate_content.call_count == 2

print("PASS: Retry limit enforced")


# Test 4: Invalid source evidence

invalid_evidence = deepcopy(valid_analysis)

invalid_evidence["checklist"][0]["sources"][0]["quote"] = (
    "The tenant must pay Rs. 100."
)

client, context = create_mock_client([
    mock_response(invalid_evidence)
])

with patch(
    "services.ai_service.get_gemini_client",
    return_value=context
):

    try:

        analyze_document(pages, "te")

    except ValueError as error:

        assert "AI evidence validation failed" in str(error)

    else:

        raise AssertionError(
            "Invalid evidence should have been rejected."
        )

    assert client.models.generate_content.call_count == 1

print("PASS: Invalid source evidence rejected without retry")


print("\nAll language retry tests passed.")