
from flask import Flask, render_template, request, jsonify
from utils.validators import validate_document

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

    return jsonify({
        "message": message,
        "filename": document.filename,
        "content_type": document.content_type,
        "file_size": len(file_data)
    }), 200


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Upload exceeds the 10 MB limit"}), 413


if __name__ == "__main__":
    app.run(debug=True)
