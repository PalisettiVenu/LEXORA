
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

image = Image.new("RGB", (1000, 700), "white")
draw = ImageDraw.Draw(image)

font = ImageFont.truetype("arial.ttf", 28)
heading_font = ImageFont.truetype("arial.ttf", 40)

draw.text(
    (50, 40),
    "RENTAL AGREEMENT",
    fill="black",
    font=heading_font
)

lines = [
    "Landlord: Ravi Kumar",
    "Tenant: Priya Sharma",
    "Monthly Rent: Rs. 8,000",
    "Security Deposit: Rs. 20,000",
    "Payment Deadline: 5th of every month",
    "Notice Period: 30 days",
    "Late Payment Fee: Rs. 500"
]

y = 130

for line in lines:
    draw.text((50, y), line, fill="black", font=font)
    y += 65

image_path = Path(os.environ["TEMP"]) / "sample_document.png"

image.save(image_path, format="PNG")

print("Sample image created successfully.")
print("Saved at:", image_path)
