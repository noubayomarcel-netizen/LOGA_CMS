"""
LOGA CMS - Generate Sample Images Script (scripts/generate_sample_images.py)
Generates placeholder images for testing athlete photos, flags, and bracket diagrams.
Uses Pillow (PIL) to create simple images with text labels.
"""

import os
from PIL import Image, ImageDraw, ImageFont

EXPORTS_DIR = "exports/sample_images"

# Sample categories of images
IMAGE_TYPES = [
    ("flag_CM", "Cameroon Flag"),
    ("flag_US", "United States Flag"),
    ("flag_FR", "France Flag"),
    ("athlete_placeholder", "Athlete Photo"),
    ("bracket_placeholder", "Bracket Diagram"),
]


def generate_image(filename: str, label: str, size=(300, 200), bg_color=(240, 240, 240)):
    """
    Generate a simple placeholder image with a text label.
    """
    img = Image.new("RGB", size, color=bg_color)
    draw = ImageDraw.Draw(img)

    # Try to load a default font
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        font = ImageFont.load_default()

    # Center text
    text_w, text_h = draw.textsize(label, font=font)
    position = ((size[0] - text_w) // 2, (size[1] - text_h) // 2)

    draw.text(position, label, fill=(0, 0, 0), font=font)

    # Save image
    filepath = os.path.join(EXPORTS_DIR, f"{filename}.png")
    os.makedirs(EXPORTS_DIR, exist_ok=True)
    img.save(filepath)
    print(f"[Image] Generated {filepath}")


def generate_sample_images():
    """
    Generate all sample images defined in IMAGE_TYPES.
    """
    for filename, label in IMAGE_TYPES:
        generate_image(filename, label)


if __name__ == "__main__":
    generate_sample_images()
    print("[Done] Sample images generated in exports/sample_images/")
