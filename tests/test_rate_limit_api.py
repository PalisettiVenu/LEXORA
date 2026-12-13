
from unittest.mock import patch

from app import app
from utils.rate_limiter import RateLimiter


app.config["TESTING"] = False
app.config["RATE_LIMIT_ENABLED"] = True

client = app.test_client()

test_limiter = RateLimiter(
    limits={
        "/upload": 2,
        "/analyze": 2,
        "/chat": 3
    },
    window_seconds=60
)


with patch("app.rate_limiter", test_limiter):

    with patch("app.analyze_document") as mock_ai:

        for _ in range(2):

            response = client.post(
                "/analyze",
                json={}
            )

            assert response.status_code == 400

        print("PASS: Requests within limit reach validation")

        response = client.post(
            "/analyze",
            json={}
        )

        assert response.status_code == 429

        print("PASS: Excessive requests rejected")

        data = response.get_json()

        assert "Too many requests" in data["error"]

        print("PASS: Friendly rate limit error")

        assert int(response.headers["Retry-After"]) > 0

        print("PASS: Retry-After header provided")

        assert data["retry_after"] > 0

        print("PASS: Retry waiting time provided")

        mock_ai.assert_not_called()

        print("PASS: Rejected requests do not call AI")

    response = client.post(
        "/chat",
        json={}
    )

    assert response.status_code == 400

    print("PASS: Other endpoint remains available")

    response = client.get("/")

    assert response.status_code == 200

    print("PASS: Homepage remains available")

    response = client.get("/static/css/style.css")

    assert response.status_code == 200

    print("PASS: Static files remain available")

    app.config["RATE_LIMIT_ENABLED"] = False

    response = client.post(
        "/analyze",
        json={}
    )

    assert response.status_code == 400

    print("PASS: Rate limiter can be disabled")


app.config["RATE_LIMIT_ENABLED"] = True

print("\nAll rate limit API tests passed.")
