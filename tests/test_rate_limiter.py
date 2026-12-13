
from unittest.mock import patch

from utils.rate_limiter import RateLimiter


limiter = RateLimiter(
    limits={
        "/upload": 2,
        "/analyze": 3,
        "/chat": 5
    },
    window_seconds=60
)


with patch(
    "utils.rate_limiter.monotonic",
    return_value=100.0
):

    assert limiter.check("/upload") == (True, 0)
    print("PASS: First upload request accepted")

    assert limiter.check("/upload") == (True, 0)
    print("PASS: Second upload request accepted")

    allowed, retry_after = limiter.check("/upload")

    assert allowed is False
    assert retry_after == 60

    print("PASS: Excessive upload request rejected")

    assert limiter.check("/analyze") == (True, 0)
    print("PASS: Independent endpoint limits")

    assert limiter.check("/") == (True, 0)
    print("PASS: Homepage remains unrestricted")

    assert limiter.check("/static/css/style.css") == (True, 0)
    print("PASS: Static files remain unrestricted")


with patch(
    "utils.rate_limiter.monotonic",
    return_value=130.0
):

    allowed, retry_after = limiter.check("/upload")

    assert allowed is False
    assert retry_after == 30

    print("PASS: Correct retry waiting time")


with patch(
    "utils.rate_limiter.monotonic",
    return_value=161.0
):

    assert limiter.check("/upload") == (True, 0)
    print("PASS: Requests accepted after window expires")


print("\nAll rate limiter tests passed.")
