
import os
from pathlib import Path
from PIL import Image

temp_dir = Path(os.environ["TEMP"])

image = Image.new("RGB", (800, 600), "white")

image.save(temp_dir / "blank_image.png")
image.save(temp_dir / "blank_document.pdf", format="PDF")

print("Blank image created successfully.")
print("Blank PDF created successfully.")
