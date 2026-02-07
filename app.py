"""
Image Overlay App - Web version. Place one image on top of another and save as WebP.
"""

import io
import zipfile
from pathlib import Path

from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50MB max
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp", "gif"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def overlay_images(
    base: Image.Image,
    overlay: Image.Image,
    position: str = "center",
    custom_x: int | None = None,
    custom_y: int | None = None,
) -> Image.Image:
    """Overlay one image on another. Returns RGBA PIL Image."""
    base = base.convert("RGBA")
    overlay = overlay.convert("RGBA")
    base_w, base_h = base.size
    overlay_w, overlay_h = overlay.size

    if position == "custom" and custom_x is not None and custom_y is not None:
        x, y = int(custom_x), int(custom_y)
    elif position == "center":
        x = (base_w - overlay_w) // 2
        y = (base_h - overlay_h) // 2
    elif position == "top-left":
        x, y = 0, 0
    elif position == "top-right":
        x, y = base_w - overlay_w, 0
    elif position == "bottom":
        x = (base_w - overlay_w) // 2
        y = base_h - overlay_h
    elif position == "bottom-left":
        x, y = 0, base_h - overlay_h
    elif position == "bottom-right":
        x, y = base_w - overlay_w, base_h - overlay_h
    else:
        x, y = (base_w - overlay_w) // 2, (base_h - overlay_h) // 2

    result = base.copy()
    result.paste(overlay, (x, y), overlay)
    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/process", methods=["POST"])
def process():
    if "base_images" not in request.files and "base_image" not in request.files:
        return jsonify({"error": "No base images provided"}), 400
    if "overlay" not in request.files or request.files["overlay"].filename == "":
        return jsonify({"error": "No overlay image provided"}), 400

    overlay_file = request.files["overlay"]
    if not allowed_file(overlay_file.filename):
        return jsonify({"error": "Invalid overlay image format"}), 400

    base_files = request.files.getlist("base_images") or request.files.getlist("base_image")
    base_files = [f for f in base_files if f and f.filename and allowed_file(f.filename)]
    if not base_files:
        return jsonify({"error": "No valid base images provided"}), 400

    position = request.form.get("position", "center")
    custom_x = request.form.get("custom_x", "0") if position == "custom" else None
    custom_y = request.form.get("custom_y", "0") if position == "custom" else None

    if position == "custom":
        try:
            int(custom_x)
            int(custom_y)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid custom X/Y values"}), 400

    try:
        overlay_img = Image.open(overlay_file).convert("RGBA")
    except Exception as e:
        return jsonify({"error": f"Could not load overlay image: {e}"}), 400

    outputs = []
    for base_file in base_files:
        try:
            base_img = Image.open(base_file).convert("RGBA")
        except Exception as e:
            continue
        result = overlay_images(base_img, overlay_img, position, custom_x, custom_y)
        buf = io.BytesIO()
        result.save(buf, "WEBP", quality=90)
        buf.seek(0)
        stem = Path(secure_filename(base_file.filename)).stem
        outputs.append((f"{stem}.webp", buf.getvalue()))

    if not outputs:
        return jsonify({"error": "Could not process any images"}), 500

    if len(outputs) == 1:
        return send_file(
            io.BytesIO(outputs[0][1]),
            mimetype="image/webp",
            as_attachment=True,
            download_name=outputs[0][0],
        )

    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in outputs:
            zf.writestr(name, data)
    zip_buf.seek(0)
    return send_file(
        zip_buf,
        mimetype="application/zip",
        as_attachment=True,
        download_name="overlay_results.zip",
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
