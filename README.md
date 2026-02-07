# Image Overlay App

Place one image on top of another and save the result as WebP format.

## Setup

1. Install Python 3.8+ if needed
2. Install dependencies:

```
pip install -r requirements.txt
```

## Usage

**GUI mode:**
```
python app.py
```

- Click **Browse** to select the base (background) image
- Click **Browse** to select the overlay image (placed on top)
- Choose overlay position: center, top-left, top-right, bottom-left, or bottom-right
- Choose where to save the output (automatically saved as `.webp`)
- Click **Overlay & Save WebP**

**CLI / programmatic:**
```python
from app import overlay_images

overlay_images(
    base_path="background.png",
    overlay_path="logo.png",
    output_path="result.webp",
    position="center"  # or "top-left", "top-right", "bottom-left", "bottom-right"
)
```

## Supported input formats

PNG, JPG, JPEG, WebP, BMP, GIF (base and overlay can be any supported format)
