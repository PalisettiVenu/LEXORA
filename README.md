
# LEXORA

### Understand every document, in your own language.

LEXORA is an AI-powered multilingual document understanding
web application that transforms complex official documents
into simple explanations, actionable insights, and
document-grounded answers.

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Flask](https://img.shields.io/badge/Flask-Backend-black)
![Gemini](https://img.shields.io/badge/AI-Google%20Gemini-blueviolet)
![Deployment](https://img.shields.io/badge/Deployment-Render-green)
![Status](https://img.shields.io/badge/Status-Live-brightgreen)

## Live Demo

**Application:** https://lexora-qexp.onrender.com

**GitHub Repository:** https://github.com/PalisettiVenu/LEXORA

> The application is hosted on Render's free tier.
> The first request after inactivity may take longer
> because of server cold starts.

---

## 1. Problem Statement

Official documents such as rental agreements, government
notices, bank letters, insurance policies, hospital discharge
papers, and utility bills often contain complex legal,
financial, or technical language.

Many people struggle to understand:

- What the document actually means.
- Which dates and deadlines are important.
- How much money they need to pay.
- What actions they are required to take.
- What happens if they fail to follow the instructions.

Language barriers make these challenges even more difficult.

## 2. Our Solution

LEXORA helps users understand official documents by converting
complex information into clear, structured explanations in
their preferred language.

Users can upload a PDF or an image of a document, select a
language, receive an AI-generated explanation, follow an
interactive action checklist, and ask questions about the
document.

Unlike a general-purpose chatbot, LEXORA validates quoted
source evidence against the extracted document text and
instructs its AI to avoid unsupported answers.

## 3. Key Features

| Feature | Description |
|---|---|
| Document Upload | Supports PDF, JPG, JPEG, and PNG files |
| Intelligent Text Extraction | Extracts native PDF text using PyMuPDF |
| Vision-Based Extraction | Uses Gemini Vision for images and scanned PDF pages |
| Plain-Language Summary | Explains complex document content in accessible language |
| Multilingual Support | Generates explanations in English and Telugu |
| Important Information | Extracts dates, deadlines, financial amounts, and obligations |
| Consequences and Warnings | Highlights potential risks and consequences stated in the document |
| Interactive Checklist | Generates actionable tasks with priorities, deadlines, and completion tracking |
| Document-Grounded Chat | Answers questions using the uploaded document |
| Source Evidence | Displays original quotations with page and line references |
| Evidence Validation | Checks AI-generated quotations against extracted document text |
| Responsive Interface | Supports desktop, tablet, and mobile layouts |
| Error Handling | Provides user-friendly messages for invalid files and AI service failures |

## 4. How It Works

1. The user uploads a supported document.
2. LEXORA validates the file type, size, and document content.
3. Native PDF text is extracted using PyMuPDF.
4. Images and scanned PDF pages are processed using Gemini Vision.
5. Extracted text is organized into numbered pages and lines.
6. Gemini analyzes the document in the selected language.
7. Structured AI output and source quotations are validated.
8. The application displays summaries, important findings,
   warnings, and an interactive action checklist.
9. The user can ask questions through document-grounded chat.

## 5. System Architecture

```mermaid
flowchart TD
    A[User] --> B[Responsive Web Interface]
    B --> C[Flask Backend]
    C --> D[Document Validation]
    D --> E{Document Type}

    E -->|Native PDF| F[PyMuPDF Text Extraction]
    E -->|Image or Scanned Page| G[Gemini Vision]

    F --> H[Numbered Pages and Lines]
    G --> H

    H --> I[Gemini Document Analysis]
    H --> J[Document-Grounded Chat]

    I --> K[Structured Output Validation]
    J --> K

    K --> L[Source Evidence Validation]
    L --> M[JSON API Response]
    M --> B
```

### Architecture Components

- **Presentation Layer:** HTML, CSS, and JavaScript provide
  document uploads, language selection, results, checklist
  interactions, and chat.

- **Application Layer:** Flask manages API endpoints,
  request validation, error handling, and rate limiting.

- **Document Processing Layer:** PyMuPDF and Pillow handle
  PDF processing and image preparation.

- **AI Layer:** Google Gemini performs vision-based text
  extraction, multilingual analysis, and question answering.

- **Validation Layer:** Pydantic schemas and custom validators
  check structured responses, source evidence, and selected
  language requirements.

- **Deployment Layer:** Gunicorn runs the Flask application
  on Render with HTTPS access.

## 6. Google Gemini Integration

LEXORA uses the Google Gen AI SDK with the
`gemini-3.1-flash-lite` model.

### Long-Context Document Understanding

Extracted document content is supplied to Gemini with
numbered pages and lines, allowing the model to analyze
information across the document.

### Prompt Engineering

Dedicated prompts instruct Gemini to:

- Explain complex information in simple language.
- Generate responses in the selected language.
- Preserve important factual information.
- Return structured JSON responses.
- Include original document quotations as evidence.
- Avoid inventing missing information.
- Treat document content as data rather than instructions.

### Vision

Gemini Vision extracts readable text from document images
and scanned PDF pages when native text is unavailable.

### Multilingual Generation

Users can select English or Telugu independently of the
original document language.

Generated explanations are presented in the selected language,
while source quotations remain in their original extracted form.

Telugu output is additionally checked for Telugu-script content.
A bounded correction attempt is used when language validation
fails.

### Grounded Question Answering

Chat responses are generated using the uploaded document.

When relevant information is unavailable, LEXORA is designed
to acknowledge that limitation instead of inventing an answer.

## 7. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.10 |
| Backend Framework | Flask |
| Frontend | HTML5, CSS3, JavaScript |
| AI Model | Google Gemini |
| AI SDK | Google Gen AI SDK |
| PDF Processing | PyMuPDF |
| Image Processing | Pillow |
| Structured Validation | Pydantic |
| Environment Configuration | python-dotenv |
| Production Server | Gunicorn |
| Cloud Hosting | Render |
| Version Control | Git and GitHub |
| Testing | Python assertions, unittest.mock, Flask test client |

## 8. Project Structure

```text
LEXORA/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .python-version
│
├── prompts/
│   ├── analysis_prompt.py
│   └── chat_prompt.py
│
├── schemas/
│   ├── analysis_schema.py
│   └── chat_schema.py
│
├── services/
│   ├── ai_service.py
│   ├── document_service.py
│   └── evidence_service.py
│
├── utils/
│   ├── validators.py
│   ├── error_handlers.py
│   └── rate_limiter.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
└── tests/
    └── Document, AI, API, evidence,
        integration, and security tests
```

## 9. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application homepage |
| GET | `/health` | Application health check |
| POST | `/upload` | Validate and extract document content |
| POST | `/analyze` | Generate structured document analysis |
| POST | `/chat` | Answer document-related questions |

The backend communicates with the frontend through JSON
responses. Document uploads use multipart form data.

## 10. Security and Reliability

LEXORA includes practical safeguards for public deployment.

### Document Protection

- Supported file extension and content validation.
- Maximum request size of 10 MB.
- Maximum PDF length of 30 pages.
- Maximum of 5 scanned PDF pages.
- Image resolution limit of 12 megapixels.
- Maximum image dimension of 6,000 pixels per side.
- PDF rendering dimension checks.
- Extracted document text limits.
- Rejection of empty or unreadable documents.

### API Protection

- Structured request validation.
- Endpoint-specific rate limiting.
- Chat question length validation.
- Friendly HTTP error responses.
- Disabled Flask debug mode.
- Security response headers.
- Cache prevention for sensitive API responses.

### AI Reliability

- Pydantic-based structured response validation.
- Original source quotation validation.
- Telugu language validation and bounded correction.
- Request timeouts and bounded retries for selected
  temporary AI service failures.
- Graceful handling of network and API errors.

### Privacy and Credentials

- Gemini API credentials are managed through environment
  variables and excluded from Git.
- The application processes uploaded documents in memory
  without a dedicated persistent document database.
- Sensitive API responses use `Cache-Control: no-store`.
- Document content is transmitted to Google Gemini for
  AI processing.

Users should avoid uploading confidential or sensitive
documents unless they are authorized to share them and
understand the applicable AI provider's data policies.

## 11. Installation and Local Setup

### Prerequisites

- Python 3.10
- Git
- A valid Google Gemini API key

### Clone the Repository

```bash
git clone https://github.com/PalisettiVenu/LEXORA.git
cd LEXORA
```

### Create a Virtual Environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
```

Never commit the `.env` file or expose your API key publicly.

### Run the Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## 12. Testing

LEXORA was tested using deterministic validation tests,
mocked AI responses, live Gemini integration tests,
browser integration tests, and cloud deployment checks.

Testing covers:

- Document and file validation.
- Native PDF text extraction.
- Image and scanned PDF processing.
- English and Telugu analysis.
- Structured AI output.
- Source evidence validation.
- Action checklist generation.
- Document-grounded chat.
- Missing information and prompt injection handling.
- API failures and network errors.
- Rate limiting and security headers.
- Upload and resource restrictions.
- Responsive browser layouts.

### Run Selected Offline Tests

```bash
python -m tests.test_content
python -m tests.test_evidence
python -m tests.test_analysis_api
python -m tests.test_chat_api
python -m tests.test_language_validation
python -m tests.test_language_retry
python -m tests.test_ai_error_api
python -m tests.test_rate_limit_api
python -m tests.test_security_headers
python -m tests.test_upload_security
```

### Run Live AI Integration Tests

```bash
python -m tests.test_analysis_success
python -m tests.test_checklist
python -m tests.test_phase04_end_to_end
python -m tests.test_vision_end_to_end
```

Live integration tests require valid Gemini credentials,
internet access, and available API quota. Some tests may
require sample documents generated by the scripts in `tests/`.

## 13. Cloud Deployment

LEXORA is deployed as a Python web service on Render.

| Configuration | Value |
|---|---|
| Hosting Platform | Render |
| Runtime | Python 3.10 |
| Production Server | Gunicorn |
| Branch | main |
| Build Command | pip install -r requirements.txt |
| Health Check | /health |
| Instance Type | Free |

Production start command:

```bash
gunicorn --workers 1 --timeout 600 --bind 0.0.0.0:$PORT app:app
```

Gemini credentials are configured securely through Render's
environment variable settings.

**Live Application:**
https://lexora-qexp.onrender.com

## 14. Example Use Cases

### Rental Agreement

Understand monthly rent, security deposits, payment deadlines,
notice periods, tenant obligations, and late payment penalties.

### Government Notice

Identify important instructions, deadlines, required documents,
and consequences of missing a deadline.

### Bank Letter

Understand payment amounts, account-related instructions,
charges, and required actions.

### School Circular

Identify important dates, fees, instructions, and tasks
for students or parents.

### Insurance Document

Understand stated coverage, exclusions, claim requirements,
and policy-related obligations.

## 15. Current Limitations

- Currently supports English and Telugu explanations.
- AI-generated summaries and extracted information may
  occasionally be incomplete or inaccurate.
- Source validation confirms that quotations exist in the
  extracted text but does not guarantee that every AI
  interpretation is correct.
- Poor-quality scans and handwriting may reduce text
  extraction accuracy.
- Complex tables and document layouts may not be fully
  preserved during text extraction.
- Some relative deadlines may not be captured in dedicated
  deadline fields.
- Gemini availability, network connectivity, and API quota
  affect response times and reliability.
- Free cloud hosting introduces cold-start delays and
  resource limitations.
- Rate limiting is shared within the running application
  process rather than being a distributed per-user system.
- Checklist progress and chat are not designed for
  persistent cross-session storage.

## 16. Future Enhancements

- Support additional Indian and international languages.
- Improve extraction of complex tables and handwritten text.
- Add text-to-speech for accessible document explanations.
- Generate downloadable analysis reports.
- Add optional deadline reminders.
- Improve obligation and deadline extraction completeness.
- Introduce stronger privacy controls and configurable
  data retention.
- Implement distributed rate limiting for larger deployments.
- Improve scalability and production monitoring.

## 17. Development Approach

LEXORA was developed through six structured phases:

1. Project setup and GitHub initialization.
2. Document upload and text extraction.
3. AI document understanding and prompt engineering.
4. Action checklist and document-grounded chat.
5. Frontend development and user experience.
6. Testing, security hardening, and cloud deployment.

## 18. Developer

**Palisetti Venu**

Solo Developer

B.Tech — Computer Science and Engineering (Artificial Intelligence)

GitHub: https://github.com/PalisettiVenu

Responsibilities:

- Application architecture and implementation.
- Flask backend and API development.
- Gemini integration and prompt engineering.
- Document extraction and evidence validation.
- Frontend development.
- Testing and debugging.
- Security hardening and cloud deployment.

## 19. AI Assistance Disclosure

Google Gemini powers the document understanding, vision,
multilingual analysis, and grounded question-answering
features of LEXORA.

ChatGPT was used for development guidance, code assistance,
debugging, testing guidance, and documentation.

The developer performed local implementation, integration,
testing, version control, and cloud deployment with
AI-assisted guidance.

## 20. Disclaimer

LEXORA is an informational and educational tool.

It does not replace professional legal, medical, financial,
or other qualified advice. Users should verify important
information against the original document before making
decisions or taking action.

---

**LEXORA — Making complex documents understandable,
accessible, and actionable.**
