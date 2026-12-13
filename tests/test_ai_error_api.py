import io
import httpx

from unittest.mock import patch
from google.genai import errors

from app import app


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

analysis_payload = {
    "pages": pages,
    "language": "en"
}


chat_payload = {
    "pages": pages,
    "language": "en",
    "question": "What is the monthly rent?"
}


def server_error():

    return errors.ServerError(
        503,
        {
            "error": {
                "code": 503,
                "message": "PRIVATE_SERVER_DETAILS"
            }
        }
    )


def quota_error():

    return errors.ClientError(
        429,
        {
            "error": {
                "code": 429,
                "message": "Simulated quota exceeded"
            }
        }
    )


def check_response(
    name,
    response,
    expected_status,
    expected_message
):
    print("Actual status:", response.status_code)
    print("Actual response:", response.get_json())

    assert response.status_code == expected_status, (
        f"{name}: Expected {expected_status}, "
        f"got {response.status_code}"
    )

    data = response.get_json()

    assert "error" in data

    assert expected_message in data["error"], (
        f"{name}: Unexpected message: {data['error']}"
    )

    assert "PRIVATE_SERVER_DETAILS" not in data["error"]

    print(f"PASS: {name}")


# ----------------------------------------
# Document analysis API
# ----------------------------------------

analysis_cases = [
    (
        "Analysis - Gemini overload",
        server_error(),
        503,
        "temporarily busy"
    ),
    (
        "Analysis - Quota exceeded",
        quota_error(),
        429,
        "usage limit"
    ),
    (
        "Analysis - Request timeout",
        httpx.ReadTimeout("Simulated timeout"),
        504,
        "taking longer"
    ),
    (
        "Analysis - Network failure",
        httpx.ConnectError("Simulated network failure"),
        503,
        "Unable to connect"
    ),
    (
        "Analysis - Unexpected failure",
        RuntimeError("Simulated failure"),
        502,
        "Unable to analyze"
    )
]


for name, error, status, message in analysis_cases:

    with patch(
        "app.analyze_document",
        side_effect=error
    ) as mock_analysis:

        response = client.post(
            "/analyze",
            json=analysis_payload
        )

        check_response(
            name,
            response,
            status,
            message
        )

        mock_analysis.assert_called_once()


# ----------------------------------------
# Document chat API
# ----------------------------------------

chat_cases = [
    (
        "Chat - Gemini overload",
        server_error(),
        503,
        "temporarily busy"
    ),
    (
        "Chat - Unexpected failure",
        RuntimeError("Simulated failure"),
        502,
        "Unable to answer"
    )
]


for name, error, status, message in chat_cases:

    with patch(
        "app.answer_document_question",
        side_effect=error
    ) as mock_chat:

        response = client.post(
            "/chat",
            json=chat_payload
        )

        check_response(
            name,
            response,
            status,
            message
        )

        mock_chat.assert_called_once()


# ----------------------------------------
# Document upload API
# ----------------------------------------

upload_cases = [
    (
        "PDF upload - Gemini overload",
        "sample.pdf",
        "app.extract_pdf_text",
        server_error(),
        503,
        "temporarily busy"
    ),
    (
        "Image upload - Gemini overload",
        "sample.png",
        "app.extract_document_image",
        server_error(),
        503,
        "temporarily busy"
    ),
    (
        "PDF upload - Unexpected failure",
        "sample.pdf",
        "app.extract_pdf_text",
        RuntimeError("Simulated failure"),
        422,
        "Unable to extract text"
    ),
    (
        "Image upload - Unexpected failure",
        "sample.png",
        "app.extract_document_image",
        RuntimeError("Simulated failure"),
        422,
        "Unable to process"
    )
]


for (
    name,
    filename,
    target,
    error,
    status,
    message
) in upload_cases:

    with patch(
        "app.validate_document",
        return_value=(True, None)
    ):

        with patch(
            target,
            side_effect=error
        ) as mock_extraction:

            response = client.post(
                "/upload",
                data={
                    "document": (
                        io.BytesIO(b"mock document"),
                        filename
                    )
                },
                content_type="multipart/form-data"
            )

            check_response(
                name,
                response,
                status,
                message
            )

            mock_extraction.assert_called_once()


print("\nAll AI error API integration tests passed.")