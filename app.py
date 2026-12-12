
from flask import Flask, render_template, request, jsonify

from utils.validators import (
    validate_document,
    validate_document_content
)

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



@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Upload exceeds the 10 MB limit"}), 413


if __name__ == "__main__":
    app.run(debug=True)
