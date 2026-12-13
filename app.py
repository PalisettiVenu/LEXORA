
import os
from pathlib import Path

from flask import Flask, render_template, request, jsonify

from utils.validators import (
    validate_document,
    validate_document_content,
    validate_analysis_input,
    validate_chat_question
)

from utils.error_handlers import get_ai_error_response

from services.ai_service import (
    analyze_document,
    answer_document_question
)

from services.document_service import (
    extract_pdf_text,
    extract_document_image
)

from prompts.analysis_prompt import SUPPORTED_LANGUAGES

from utils.error_handlers import get_ai_error_response
from utils.rate_limiter import RateLimiter

# ----------------------------------------
# Application configuration
# ----------------------------------------

app = Flask(__name__)

# Limit the total request size to 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024



# ----------------------------------------
# API rate limiting
# ----------------------------------------

app.config["RATE_LIMIT_ENABLED"] = True

rate_limiter = RateLimiter(
    limits={
        "/upload": 10,
        "/analyze": 10,
        "/chat": 30
    },
    window_seconds=60
)


@app.before_request
def enforce_rate_limit():

    if not app.config["RATE_LIMIT_ENABLED"]:
        return None

    if app.testing:
        return None

    if request.method != "POST":
        return None

    allowed, retry_after = rate_limiter.check(
        request.path
    )

    if not allowed:

        response = jsonify({
            "error": (
                "Too many requests. "
                "Please wait and try again."
            ),
            "retry_after": retry_after
        })

        response.status_code = 429

        response.headers["Retry-After"] = str(
            retry_after
        )

        return response

    return None




# ----------------------------------------
# Home page
# ----------------------------------------

@app.route("/")
def home():

    return render_template("index.html")


# ----------------------------------------
# Application health check
# ----------------------------------------

@app.route("/health", methods=["GET"])
def health_check():

    return jsonify({
        "status": "healthy",
        "application": "LEXORA"
    }), 200


# ----------------------------------------
# Document upload and text extraction
# ----------------------------------------

@app.route("/upload", methods=["POST"])
def upload_document():

    if "document" not in request.files:
        return jsonify({
            "error": "No document provided"
        }), 400

    document = request.files["document"]

    if document.filename == "":
        return jsonify({
            "error": "No file selected"
        }), 400

    file_data = document.read()

    # Validate uploaded document
    is_valid, message = validate_document(
        document.filename,
        file_data
    )

    if not is_valid:
        return jsonify({
            "error": message
        }), 400

    extension = Path(document.filename).suffix.lower()

    # Process PDF documents
    if extension == ".pdf":

        try:

            pages = extract_pdf_text(file_data)

            valid, error = validate_document_content(pages)

            if not valid:
                return jsonify({
                    "error": error
                }), 400

            return jsonify({
                "message": "PDF processed successfully",
                "filename": document.filename,
                "page_count": len(pages),
                "pages": pages
            }), 200

        except ValueError as error:

            return jsonify({
                "error": str(error)
            }), 400

        except Exception as error:

            ai_error = get_ai_error_response(error)

            if ai_error is not None:

                message, status_code = ai_error

                app.logger.warning(
                    "PDF AI extraction failed: %s",
                    type(error).__name__
                )

                return jsonify({
                    "error": message
                }), status_code

            app.logger.error(
                "PDF extraction failed: %s",
                type(error).__name__
            )

            return jsonify({
                "error": "Unable to extract text from the PDF."
            }), 422

    # Process image documents
    try:

        pages = extract_document_image(file_data)

        valid, error = validate_document_content(pages)

        if not valid:
            return jsonify({
                "error": error
            }), 400

        return jsonify({
            "message": "Image processed successfully.",
            "filename": document.filename,
            "page_count": len(pages),
            "pages": pages
        }), 200

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except Exception as error:

        ai_error = get_ai_error_response(error)

        if ai_error is not None:

            message, status_code = ai_error

            app.logger.warning(
                "Image AI extraction failed: %s",
                type(error).__name__
            )

            return jsonify({
                "error": message
            }), status_code

        app.logger.error(
            "Image extraction failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": "Unable to process the document image."
        }), 422


# ----------------------------------------
# AI document analysis
# ----------------------------------------

@app.route("/analyze", methods=["POST"])
def analyze_uploaded_document():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON request."
        }), 400

    pages = data.get("pages")
    language = data.get("language", "en")

    # Validate selected language
    if (
        not isinstance(language, str)
        or language not in SUPPORTED_LANGUAGES
    ):
        return jsonify({
            "error": "Unsupported language."
        }), 400

    # Validate document pages
    valid, error = validate_analysis_input(pages)

    if not valid:
        return jsonify({
            "error": error
        }), 400

    try:

        analysis = analyze_document(
            pages,
            language
        )

        return jsonify({
            "message": "Document analyzed successfully.",
            "analysis": analysis
        }), 200

    except Exception as error:

        ai_error = get_ai_error_response(error)

        if ai_error is not None:

            message, status_code = ai_error

            app.logger.warning(
                "Document AI analysis failed: %s",
                type(error).__name__
            )

            return jsonify({
                "error": message
            }), status_code

        app.logger.error(
            "Document analysis failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": "Unable to analyze the document. Please try again."
        }), 502


# ----------------------------------------
# Document-grounded chat
# ----------------------------------------

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON request."
        }), 400

    pages = data.get("pages")
    question = data.get("question")
    language = data.get("language", "en")

    # Validate selected language
    if (
        not isinstance(language, str)
        or language not in SUPPORTED_LANGUAGES
    ):
        return jsonify({
            "error": "Unsupported language."
        }), 400

    # Validate document pages
    valid, message = validate_analysis_input(pages)

    if not valid:
        return jsonify({
            "error": message
        }), 400

    # Validate chat question
    valid, message = validate_chat_question(question)

    if not valid:
        return jsonify({
            "error": message
        }), 400

    try:

        result = answer_document_question(
            pages,
            question.strip(),
            language
        )

        return jsonify({
            "message": "Question answered successfully.",
            "chat": result
        }), 200

    except Exception as error:

        ai_error = get_ai_error_response(error)

        if ai_error is not None:

            message, status_code = ai_error

            app.logger.warning(
                "Document AI chat failed: %s",
                type(error).__name__
            )

            return jsonify({
                "error": message
            }), status_code

        app.logger.error(
            "Document chat failed: %s",
            type(error).__name__
        )

        return jsonify({
            "error": "Unable to answer the question. Please try again."
        }), 502




# ----------------------------------------
# Security response headers
# ----------------------------------------

@app.after_request
def add_security_headers(response):

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = "no-referrer"

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    # Prevent caching sensitive document responses
    if request.path in {
        "/upload",
        "/analyze",
        "/chat"
    }:

        response.headers["Cache-Control"] = "no-store"

    return response



# ----------------------------------------
# Application error handlers
# ----------------------------------------

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "error": "Upload exceeds the 10 MB limit"
    }), 413


# ----------------------------------------
# Application entry point
# ----------------------------------------

if __name__ == "__main__":

    port = int(os.getenv("PORT", "5000"))

    app.run(
        host="127.0.0.1",
        port=port,
        debug=False
    )