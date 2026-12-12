
from flask import Flask, render_template, request, jsonify

from utils.validators import (
    validate_document,
    validate_document_content,
    validate_analysis_input,
    validate_chat_question
)
from services.ai_service import (
    analyze_document,
    answer_document_question
)
from prompts.analysis_prompt import SUPPORTED_LANGUAGES

from pathlib import Path

from services.document_service import (
    extract_pdf_text,
    extract_document_image
)

app = Flask(__name__)

# Limit the total upload request size to 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.route("/")
def home():
    return render_template("index.html")



@app.route("/upload", methods=["POST"])
def upload_document():

    if "document" not in request.files:
        return jsonify({"error": "No document provided"}), 400

    document = request.files["document"]

    if document.filename == "":
        return jsonify({"error": "No file selected"}), 400

    file_data = document.read()

    is_valid, message = validate_document(
        document.filename,
        file_data
    )

    if not is_valid:
        return jsonify({"error": message}), 400

    extension = Path(document.filename).suffix.lower()

    if extension == ".pdf":

        try:
            pages = extract_pdf_text(file_data)
            valid, error = validate_document_content(pages)

            if not valid:
                return jsonify({"error": error}), 400
            

            return jsonify({
                "message": "PDF processed successfully",
                "filename": document.filename,
                "page_count": len(pages),
                "pages": pages
            }), 200

        except ValueError as error:
            return jsonify({"error": str(error)}), 400

        except Exception:
            app.logger.exception("PDF extraction failed")
            return jsonify({
                "error": "Unable to extract text from the PDF."
            }), 422

    
    try:
        pages = extract_document_image(file_data)

        return jsonify({
            "message": "Image processed successfully.",
            "filename": document.filename,
            "page_count": len(pages),
            "pages": pages
        }), 200

    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400

    except Exception:
        app.logger.exception("Image extraction failed")

        return jsonify({
            "error": "Unable to process the document image."
        }), 422

@app.route("/analyze", methods=["POST"])
def analyze_uploaded_document():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON request."
        }), 400

    pages = data.get("pages")
    language = data.get("language", "en")

    if (
        not isinstance(language, str)
        or language not in SUPPORTED_LANGUAGES
    ):
        return jsonify({
            "error": "Unsupported language."
        }), 400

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

    except Exception:

        app.logger.exception("Document analysis failed")

        return jsonify({
            "error": "Unable to analyze the document. Please try again."
        }), 502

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

    # Validate language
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

    # Validate question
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

    except Exception:

        app.logger.exception("Document chat failed.")

        return jsonify({
            "error": "Unable to answer the question. Please try again."
        }), 502



@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Upload exceeds the 10 MB limit"}), 413


if __name__ == "__main__":
    app.run(debug=True)
