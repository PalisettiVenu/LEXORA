
import os
from pathlib import Path
from PIL import Image

temp_dir = Path(os.environ["TEMP"])

image_path = temp_dir / "sample_document.png"
pdf_path = temp_dir / "sample_scanned.pdf"

with Image.open(image_path) as image:

    image = image.convert("RGB")

    image.save(pdf_path, format="PDF")

print("Scanned PDF created successfully.")
print("Saved at:", pdf_path)
