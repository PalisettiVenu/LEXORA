import json

from services.ai_service import analyze_document


pages = [
    {
        "page_number": 1,
        "lines": [
            {
                "line_number": 1,
                "text": "Residential Rental Agreement"
            },
            {
                "line_number": 2,
                "text": "The tenant shall pay monthly rent of Rs. 8000."
            },
            {
                "line_number": 3,
                "text": "Rent must be paid by the 5th of every month."
            },
            {
                "line_number": 4,
                "text": "A late payment fee of Rs. 500 shall apply."
            },
            {
                "line_number": 5,
                "text": "The tenant must pay a security deposit of Rs. 20000."
            },
            {
                "line_number": 6,
                "text": "The agreement expires on 31 December 2027."
            }
        ]
    }
]


try:

    result = analyze_document(pages, "en")

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))

    print("\nDocument analysis completed successfully.")

except Exception as error:

    print("Analysis failed:", error)