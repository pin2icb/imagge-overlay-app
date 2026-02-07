const form = document.getElementById("overlay-form");
const baseInput = document.getElementById("base-images");
const overlayInput = document.getElementById("overlay-image");
const baseDropzone = document.getElementById("base-dropzone");
const overlayDropzone = document.getElementById("overlay-dropzone");
const baseLabel = document.getElementById("base-label");
const baseCount = document.getElementById("base-count");
const overlayLabel = document.getElementById("overlay-label");
const customCoords = document.getElementById("custom-coords");
const submitBtn = document.getElementById("submit-btn");
const statusEl = document.getElementById("status");

const acceptTypes = "image/png,image/jpeg,image/jpg,image/webp,image/bmp,image/gif";

function setStatus(message, type) {
  statusEl.textContent = message;
  statusEl.className = "status " + (type || "");
}

function updateSubmitState() {
  const hasBase = baseInput.files && baseInput.files.length > 0;
  const hasOverlay = overlayInput.files && overlayInput.files.length > 0;
  submitBtn.disabled = !hasBase || !hasOverlay;
}

// Base images
baseDropzone.addEventListener("click", () => baseInput.click());

baseDropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  baseDropzone.classList.add("dragover");
});

baseDropzone.addEventListener("dragleave", () => {
  baseDropzone.classList.remove("dragover");
});

baseDropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  baseDropzone.classList.remove("dragover");
  const files = Array.from(e.dataTransfer.files).filter((f) =>
    f.type.startsWith("image/")
  );
  if (files.length) {
    const dt = new DataTransfer();
    const existing = baseInput.files ? Array.from(baseInput.files) : [];
    [...existing, ...files].forEach((f) => dt.items.add(f));
    baseInput.files = dt.files;
    updateBaseDisplay();
    updateSubmitState();
  }
});

baseInput.addEventListener("change", () => {
  updateBaseDisplay();
  updateSubmitState();
});

function updateBaseDisplay() {
  const n = baseInput.files ? baseInput.files.length : 0;
  baseCount.textContent = n ? `${n} image(s) selected` : "";
}

// Overlay
overlayDropzone.addEventListener("click", () => overlayInput.click());

overlayDropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  overlayDropzone.classList.add("dragover");
});

overlayDropzone.addEventListener("dragleave", () => {
  overlayDropzone.classList.remove("dragover");
});

overlayDropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  overlayDropzone.classList.remove("dragover");
  const file = e.dataTransfer.files[0];
  if (file && file.type.startsWith("image/")) {
    const dt = new DataTransfer();
    dt.items.add(file);
    overlayInput.files = dt.files;
    overlayLabel.textContent = file.name;
    updateSubmitState();
  }
});

overlayInput.addEventListener("change", () => {
  if (overlayInput.files && overlayInput.files[0]) {
    overlayLabel.textContent = overlayInput.files[0].name;
  } else {
    overlayLabel.textContent = "Drop overlay image or click to browse";
  }
  updateSubmitState();
});

// Custom position visibility
document.querySelectorAll('input[name="position"]').forEach((radio) => {
  radio.addEventListener("change", () => {
    customCoords.classList.toggle("visible", radio.value === "custom");
  });
});

// Form submit
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  setStatus("");

  const formData = new FormData(form);
  submitBtn.disabled = true;
  submitBtn.classList.add("loading");

  try {
    const res = await fetch("/process", {
      method: "POST",
      body: formData,
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.error || `Server error: ${res.status}`);
    }

    const blob = await res.blob();
    const cd = res.headers.get("Content-Disposition");
    let filename = "overlay_results.zip";
    const match = cd && cd.match(/filename="?([^";\n]+)"?/);
    if (match) filename = match[1];

    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);

    const count = baseInput.files ? baseInput.files.length : 1;
    setStatus(
      `Downloaded ${count} image(s) as ${count > 1 ? "ZIP" : "WebP"}`,
      "success"
    );
  } catch (err) {
    setStatus(err.message || "Something went wrong", "error");
  } finally {
    submitBtn.disabled = false;
    submitBtn.classList.remove("loading");
    updateSubmitState();
  }
});
