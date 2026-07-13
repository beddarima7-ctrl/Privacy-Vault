import tkinter as tk
import customtkinter as ctk
from tkinter import colorchooser, filedialog
from PIL import Image, ImageDraw, ImageTk
import os
from datetime import datetime

DRAWINGS_FOLDER = "data/drawings"

CANVAS_WIDTH = 600
CANVAS_HEIGHT = 420


class DrawingWindow(ctk.CTkToplevel):
    """
    A fully standalone whiteboard: pick a pen color, draw freehand,
    optionally load a background image and draw over it, then save
    the result as a PNG. Not linked to any text note.
    """

    def __init__(self, master):
        super().__init__(master)

        self.title("🎨 Drawing Board")
        self.geometry(f"{CANVAS_WIDTH + 40}x{CANVAS_HEIGHT + 150}")
        self.resizable(False, False)

        self.pen_color = "#000000"
        self.brush_size = 4

        self.pil_image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
        self.pil_draw = ImageDraw.Draw(self.pil_image)

        self.tk_bg_image = None  # keep a reference so it isn't garbage collected

        self.last_x = None
        self.last_y = None

        # ================= TOOLBAR =================

        toolbar = ctk.CTkFrame(self)
        toolbar.pack(fill="x", padx=10, pady=(10, 5))

        ctk.CTkButton(
            toolbar,
            text="🎨 Pen Color",
            width=120,
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            command=self.choose_color
        ).pack(side="left", padx=5)

        self.color_preview = ctk.CTkLabel(
            toolbar,
            text="",
            width=28,
            height=28,
            corner_radius=6,
            fg_color=self.pen_color
        )
        self.color_preview.pack(side="left", padx=5)

        ctk.CTkLabel(toolbar, text="Brush:").pack(side="left", padx=(15, 5))

        self.brush_slider = ctk.CTkSlider(
            toolbar,
            from_=1,
            to=20,
            number_of_steps=19,
            width=120,
            command=self.change_brush_size
        )
        self.brush_slider.set(self.brush_size)
        self.brush_slider.pack(side="left", padx=5)

        ctk.CTkButton(
            toolbar,
            text="📷 Upload Image",
            width=140,
            fg_color="#4F46E5",
            hover_color="#4338CA",
            command=self.upload_image
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            toolbar,
            text="🧹 Clear",
            width=90,
            fg_color="#6B7280",
            hover_color="#4B5563",
            command=self.clear_canvas
        ).pack(side="left", padx=5)

        # ================= CANVAS =================

        self.canvas = tk.Canvas(
            self,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
            bg="white",
            highlightthickness=1,
            highlightbackground="#4c1d95"
        )
        self.canvas.pack(padx=10, pady=10)

        self.canvas.bind("<Button-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<ButtonRelease-1>", self.stop_draw)

        # ================= BOTTOM BAR =================

        bottom = ctk.CTkFrame(self)
        bottom.pack(fill="x", padx=10, pady=(0, 10))

        self.status_label = ctk.CTkLabel(bottom, text="Ready to draw ✏️")
        self.status_label.pack(side="left", padx=5)

        ctk.CTkButton(
            bottom,
            text="💾 Save Drawing",
            fg_color="#10B981",
            hover_color="#059669",
            command=self.save_drawing
        ).pack(side="right", padx=5)

    # =====================================================
    # PEN / BRUSH
    # =====================================================

    def choose_color(self):

        color = colorchooser.askcolor(title="Choose pen color")

        if color and color[1]:
            self.pen_color = color[1]
            self.color_preview.configure(fg_color=self.pen_color)

    def change_brush_size(self, value):
        self.brush_size = int(float(value))

    # =====================================================
    # DRAWING
    # =====================================================

    def start_draw(self, event):
        self.last_x, self.last_y = event.x, event.y

    def draw(self, event):

        if self.last_x is not None and self.last_y is not None:

            self.canvas.create_line(
                self.last_x, self.last_y, event.x, event.y,
                fill=self.pen_color,
                width=self.brush_size,
                capstyle="round",
                smooth=True
            )

            self.pil_draw.line(
                [self.last_x, self.last_y, event.x, event.y],
                fill=self.pen_color,
                width=self.brush_size
            )

        self.last_x, self.last_y = event.x, event.y

    def stop_draw(self, event):
        self.last_x = None
        self.last_y = None

    # =====================================================
    # IMAGE UPLOAD
    # =====================================================

    def upload_image(self):

        path = filedialog.askopenfilename(
            title="Choose an image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )

        if not path:
            return

        try:
            uploaded = Image.open(path).convert("RGB")

        except Exception:
            self.status_label.configure(text="❌ Could not open image")
            return

        uploaded = uploaded.resize((CANVAS_WIDTH, CANVAS_HEIGHT))

        self.pil_image = uploaded
        self.pil_draw = ImageDraw.Draw(self.pil_image)

        self.tk_bg_image = ImageTk.PhotoImage(self.pil_image)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_bg_image)

        self.status_label.configure(text="🖼 Image loaded — draw over it!")

    # =====================================================
    # CLEAR / SAVE
    # =====================================================

    def clear_canvas(self):

        self.canvas.delete("all")

        self.pil_image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
        self.pil_draw = ImageDraw.Draw(self.pil_image)

        self.status_label.configure(text="🧹 Canvas cleared")

    def save_drawing(self):

        os.makedirs(DRAWINGS_FOLDER, exist_ok=True)

        filename = datetime.now().strftime("drawing_%Y%m%d_%H%M%S.png")
        filepath = os.path.join(DRAWINGS_FOLDER, filename)

        self.pil_image.save(filepath)

        self.status_label.configure(text=f"✅ Saved: {filepath}")