import httpx

from google.genai import errors


def get_ai_error_response(error):

    # Gemini API errors
    if isinstance(error, errors.APIError):

        status_code = getattr(error, "code", None)

        if status_code == 429:
            return (
                "The AI service has reached its usage limit. "
                "Please try again later.",
                429
            )

        if status_code in (500, 502, 503, 504):
            return (
                "The AI service is temporarily busy. "
                "Please try again shortly.",
                503
            )

        return (
            "The AI service could not process the request. "
            "Please try again later.",
            502
        )

    # Request timeout
    if isinstance(error, httpx.TimeoutException):
        return (
            "The AI service is taking longer than expected. "
            "Please try again.",
            504
        )

    # Network connectivity errors
    if isinstance(error, httpx.NetworkError):
        return (
            "Unable to connect to the AI service. "
            "Please try again.",
            503
        )

    # Unrecognized error
    return None