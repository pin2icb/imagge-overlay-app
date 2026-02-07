# Image Overlay App

Place one image on top of another and export the result as WebP. Web-based interface with drag-and-drop support.

## Setup

1. Install Python 3.10+ if needed
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python app.py
```

4. Open your browser at **http://127.0.0.1:5000**

## Usage

- **Background images**: Drop or select one or more base images. The overlay will be applied to each.
- **Overlay image**: Drop or select the image to place on top.
- **Position**: Choose where to place the overlay (center, corners, or custom X/Y pixels).
- Click **Overlay & Download WebP** to process and download:
  - Single image → downloads as `.webp`
  - Multiple images → downloads as `overlay_results.zip` containing all WebP files

## Supported formats

PNG, JPG, JPEG, WebP, BMP, GIF (base and overlay)
