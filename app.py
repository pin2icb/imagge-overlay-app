"""
Image Overlay App - Place one image on top of another and save as WebP
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from PIL import Image


def overlay_images(base_path: str, overlay_path: str, output_path: str, position: str = "center", custom_x: int | None = None, custom_y: int | None = None) -> bool:
    """
    Overlay one image on another and save as WebP.
    
    Args:
        base_path: Path to the background/base image
        overlay_path: Path to the image to place on top
        output_path: Path to save the result (will be saved as .webp)
        position: Where to place overlay - "center", "top-left", "top-right", "bottom", "bottom-left", "bottom-right", or "custom"
        custom_x: X coordinate (pixels from left) when position is "custom"
        custom_y: Y coordinate (pixels from top) when position is "custom"
    
    Returns:
        True if successful, False otherwise
    """
    try:
        base = Image.open(base_path).convert("RGBA")
        overlay = Image.open(overlay_path).convert("RGBA")
        
        # Ensure output has .webp extension
        if not output_path.lower().endswith(".webp"):
            output_path = str(Path(output_path).with_suffix(".webp"))
        
        # Calculate position for overlay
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
        
        # Create composite (base with overlay on top)
        result = base.copy()
        result.paste(overlay, (x, y), overlay)
        
        # Convert back to RGB for WebP (or keep RGBA if we want transparency)
        result.save(output_path, "WEBP", quality=90)
        
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False


class ImageOverlayApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Image Overlay App")
        self.root.geometry("500x400")
        self.root.resizable(True, True)
        
        self.base_paths: list[str] = []
        self.overlay_path = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.position_var = tk.StringVar(value="center")
        self.custom_x = tk.StringVar(value="0")
        self.custom_y = tk.StringVar(value="0")
        
        self._build_ui()
    
    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Base images (multiple)
        ttk.Label(main_frame, text="Background images (one overlay applied to each):").pack(anchor=tk.W)
        row1 = ttk.Frame(main_frame)
        row1.pack(fill=tk.X, pady=(0, 5))
        ttk.Button(row1, text="Select images...", command=self._browse_base).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row1, text="Clear", command=self._clear_base).pack(side=tk.LEFT)
        self.base_count_label = ttk.Label(main_frame, text="0 images selected")
        self.base_count_label.pack(anchor=tk.W, pady=(0, 10))
        
        # Overlay image
        ttk.Label(main_frame, text="Overlay image (on top):").pack(anchor=tk.W)
        row2 = ttk.Frame(main_frame)
        row2.pack(fill=tk.X, pady=(0, 10))
        ttk.Entry(row2, textvariable=self.overlay_path, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(row2, text="Browse...", command=self._browse_overlay).pack(side=tk.LEFT)
        
        # Position
        ttk.Label(main_frame, text="Overlay position:").pack(anchor=tk.W)
        positions = ["center", "top-left", "top-right", "bottom", "bottom-left", "bottom-right", "custom"]
        pos_frame = ttk.Frame(main_frame)
        pos_frame.pack(fill=tk.X, pady=(0, 5))
        for pos in positions:
            ttk.Radiobutton(pos_frame, text=pos.replace("-", " ").title(), variable=self.position_var, value=pos).pack(side=tk.LEFT, padx=(0, 15))
        # Custom X, Y coordinates
        custom_frame = ttk.Frame(main_frame)
        custom_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(custom_frame, text="Custom (pixels from left, top):").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Label(custom_frame, text="X:").pack(side=tk.LEFT)
        ttk.Entry(custom_frame, textvariable=self.custom_x, width=6).pack(side=tk.LEFT, padx=(0, 15))
        ttk.Label(custom_frame, text="Y:").pack(side=tk.LEFT)
        ttk.Entry(custom_frame, textvariable=self.custom_y, width=6).pack(side=tk.LEFT)
        
        # Output folder
        ttk.Label(main_frame, text="Output folder (WebP files saved here):").pack(anchor=tk.W)
        row3 = ttk.Frame(main_frame)
        row3.pack(fill=tk.X, pady=(0, 10))
        ttk.Entry(row3, textvariable=self.output_folder, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(row3, text="Browse...", command=self._browse_output).pack(side=tk.LEFT)
        
        # Process button
        ttk.Button(main_frame, text="Overlay & Save WebP", command=self._process).pack(pady=20)
        
        # Status
        self.status_label = ttk.Label(main_frame, text="", foreground="green")
        self.status_label.pack(pady=5)
    
    def _browse_base(self):
        paths = filedialog.askopenfilenames(
            title="Select background images",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.webp *.bmp *.gif"), ("All files", "*.*")]
        )
        if paths:
            for p in paths:
                if p not in self.base_paths:
                    self.base_paths.append(p)
            self.base_count_label.config(text=f"{len(self.base_paths)} image(s) selected")

    def _clear_base(self):
        self.base_paths.clear()
        self.base_count_label.config(text="0 images selected")
    
    def _browse_overlay(self):
        path = filedialog.askopenfilename(
            title="Select overlay image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.webp *.bmp *.gif"), ("All files", "*.*")]
        )
        if path:
            self.overlay_path.set(path)
    
    def _browse_output(self):
        path = filedialog.askdirectory(title="Select output folder")
        if path:
            self.output_folder.set(path)
    
    def _process(self):
        bases = self.base_paths
        overlay = self.overlay_path.get().strip()
        output_dir = self.output_folder.get().strip()
        
        if not bases:
            messagebox.showerror("Error", "Please select at least one background image.")
            return
        if not overlay:
            messagebox.showerror("Error", "Please select an overlay image.")
            return
        if not output_dir:
            messagebox.showerror("Error", "Please choose an output folder.")
            return

        output_path = Path(output_dir)
        if not output_path.exists():
            output_path.mkdir(parents=True, exist_ok=True)
        
        pos = self.position_var.get()
        custom_x = self.custom_x.get().strip() or "0" if pos == "custom" else None
        custom_y = self.custom_y.get().strip() or "0" if pos == "custom" else None
        if pos == "custom":
            try:
                int(custom_x)
                int(custom_y)
            except ValueError:
                messagebox.showerror("Error", "For Custom position, enter valid X and Y values (whole numbers).")
                return

        success_count = 0
        failed = []
        for base_path in bases:
            out_file = output_path / f"{Path(base_path).stem}.webp"
            if overlay_images(base_path, overlay, str(out_file), pos, custom_x, custom_y):
                success_count += 1
            else:
                failed.append(Path(base_path).name)

        if failed:
            self.status_label.config(text=f"Completed: {success_count} saved, {len(failed)} failed", foreground="orange")
            messagebox.showwarning("Partial success", f"Saved {success_count} image(s).\nFailed: {', '.join(failed)}")
        else:
            self.status_label.config(text=f"Saved {success_count} image(s) to {output_dir}", foreground="green")
            messagebox.showinfo("Success", f"Saved {success_count} image(s) to:\n{output_dir}")
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = ImageOverlayApp()
    app.run()
