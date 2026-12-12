
import os
import json
from pathlib import Path

from services.document_service import extract_document_image

image_path = Path(os.environ["TEMP"]) / "sample_document.png"

file_data = image_path.read_bytes()

pages = extract_document_image(file_data)

print(json.dumps(
    pages,
    indent=4,
    ensure_ascii=False
))
