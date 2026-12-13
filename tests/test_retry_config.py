import os

from unittest.mock import patch

from services.ai_service import get_gemini_client


with patch.dict(
    os.environ,
    {"GEMINI_API_KEY": "test-key"}
):

    with patch("services.ai_service.genai.Client") as mock_client:

        get_gemini_client()

        mock_client.assert_called_once()

        options = mock_client.call_args.kwargs["http_options"]
        retry = options.retry_options

        assert options.timeout == 60000
        print("PASS: Request timeout configured")

        assert retry.attempts == 3
        print("PASS: Maximum attempts configured")

        assert retry.initial_delay == 2.0
        print("PASS: Initial retry delay configured")

        assert retry.max_delay == 8.0
        print("PASS: Maximum retry delay configured")

        assert retry.exp_base == 2.0
        print("PASS: Exponential backoff configured")

        assert retry.jitter == 1.0
        print("PASS: Retry jitter configured")

        assert set(retry.http_status_codes) == {
            500, 502, 503, 504
        }
        print("PASS: Temporary server errors configured")

        assert 429 not in retry.http_status_codes
        print("PASS: Quota errors excluded from retry list")


with patch.dict(os.environ, {"GEMINI_API_KEY": ""}):

    with patch("services.ai_service.genai.Client") as mock_client:

        try:
            get_gemini_client()

        except ValueError as error:
            assert "Gemini API key is missing" in str(error)

        else:
            raise AssertionError("Missing API key was accepted")

        mock_client.assert_not_called()

print("PASS: Missing API key handled")

print("\nAll retry configuration tests passed.")