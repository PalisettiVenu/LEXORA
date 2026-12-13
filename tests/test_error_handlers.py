import httpx

from google.genai import errors
from utils.error_handlers import get_ai_error_response


def check_error(name, error, expected_status, expected_message):

    result = get_ai_error_response(error)

    assert result is not None, f"{name}: No error response"

    message, status = result

    assert status == expected_status, (
        f"{name}: Expected {expected_status}, got {status}"
    )

    assert expected_message in message, (
        f"{name}: Unexpected message: {message}"
    )

    print(f"PASS: {name}")


# Temporary Gemini server failures
for code in (500, 502, 503, 504):

    error = errors.ServerError(
        code,
        {
            "error": {
                "code": code,
                "message": "Simulated server failure"
            }
        }
    )

    check_error(
        f"Gemini server error {code}",
        error,
        503,
        "temporarily busy"
    )


# API quota exceeded
check_error(
    "Gemini quota exceeded",
    errors.ClientError(
        429,
        {
            "error": {
                "code": 429,
                "message": "Simulated quota exceeded"
            }
        }
    ),
    429,
    "usage limit"
)


# Other Gemini API error
check_error(
    "Other Gemini API error",
    errors.ClientError(
        400,
        {
            "error": {
                "code": 400,
                "message": "Simulated invalid API request"
            }
        }
    ),
    502,
    "could not process"
)


# Request timeout
check_error(
    "Request timeout",
    httpx.ReadTimeout("Simulated timeout"),
    504,
    "taking longer"
)


# Connection failure
check_error(
    "Network connection failure",
    httpx.ConnectError("Simulated connection failure"),
    503,
    "Unable to connect"
)


# Unknown exception
assert get_ai_error_response(
    RuntimeError("Unexpected failure")
) is None

print("PASS: Unexpected exception handled")


# Document validation error
assert get_ai_error_response(
    ValueError("Invalid document")
) is None

print("PASS: Document validation error preserved")


# Sensitive error details must not be exposed
sensitive_error = errors.ServerError(
    503,
    {
        "error": {
            "code": 503,
            "message": "PRIVATE_DOCUMENT_CONTENT"
        }
    }
)

message, status = get_ai_error_response(sensitive_error)

assert "PRIVATE_DOCUMENT_CONTENT" not in message

print("PASS: Sensitive error details not exposed")


print("\nAll AI error handler tests passed.")
