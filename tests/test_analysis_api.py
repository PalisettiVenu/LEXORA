from app import app

app.config["TESTING"] = True
client = app.test_client()


valid_pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "Monthly rent is Rs. 8000."
            }
        ]
    }
]


test_cases = [
    (
        "Missing document pages",
        {"language": "en"},
        400
    ),
    (
        "Empty document pages",
        {"pages": [], "language": "en"},
        400
    ),
    (
        "Unsupported language",
        {"pages": valid_pages, "language": "xyz"},
        400
    ),
    (
        "Invalid language type",
        {"pages": valid_pages, "language": ["en"]},
        400
    ),
    (
        "Invalid pages type",
        {"pages": "sample text", "language": "en"},
        400
    ),
    (
        "Invalid page structure",
        {"pages": ["sample page"], "language": "en"},
        400
    ),
    (
        "Invalid page number",
        {
            "pages": [
                {
                    "page_number": 0,
                    "lines": []
                }
            ]
        },
        400
    ),
    (
        "Empty document text",
        {
            "pages": [
                {
                    "page_number": 1,
                    "lines": []
                }
            ]
        },
        400
    ),
    (
        "Duplicate page numbers",
        {"pages": valid_pages * 2},
        400
    ),
    (
        "Duplicate line numbers",
        {
            "pages": [
                {
                    "page_number": 1,
                    "lines": valid_pages[0]["lines"] * 2
                }
            ]
        },
        400
    ),
    (
        "Document exceeds page limit",
        {
            "pages": [
                {
                    "page_number": i,
                    "lines": []
                }
                for i in range(1, 32)
            ]
        },
        400
    ),
    (
        "Document exceeds character limit",
        {
            "pages": [
                {
                    "page_number": 1,
                    "lines": [
                        {
                            "line_number": 1,
                            "text": "A" * 200001
                        }
                    ]
                }
            ]
        },
        400
    )
]


for name, payload, expected_status in test_cases:

    response = client.post(
        "/analyze",
        json=payload
    )

    assert response.status_code == expected_status, (
        f"FAILED: {name} | "
        f"Expected {expected_status}, "
        f"Received {response.status_code}"
    )

    assert "error" in response.get_json()

    print(f"PASS: {name}")


# Test invalid JSON request

response = client.post(
    "/analyze",
    data="invalid json",
    content_type="application/json"
)

assert response.status_code == 400

print("PASS: Invalid JSON request")


# Test unsupported HTTP method

response = client.get("/analyze")

assert response.status_code == 405

print("PASS: Unsupported HTTP method")


print("\nAll API input validation tests passed.")