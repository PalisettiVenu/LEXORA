
from utils.validators import validate_document_content

test_cases = {
    "Valid document": [
        {"text": "Monthly rent is Rs. 8000. Pay before the 5th."}
    ],

    "Blank document": [
        {"text": ""}
    ],

    "No readable text": [
        {"text": "NO_TEXT"}
    ],

    "Unreadable document": [
        {"text": "[UNREADABLE] [UNREADABLE]"}
    ],

    "Insufficient text": [
        {"text": "Hello"}
    ],

    "Telugu document": [
        {"text": "ప్రతి నెల 5వ తేదీకి ముందే అద్దె చెల్లించాలి."}
    ],

    "Empty pages": []
}

for name, pages in test_cases.items():

    valid, error = validate_document_content(pages)

    print(f"\n{name}")
    print("Valid:", valid)
    print("Error:", error)
