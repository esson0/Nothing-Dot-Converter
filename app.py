import ctypes
import os
import tkinter as tk
from ctypes import wintypes
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# Each pair contains the light-theme color first and dark-theme color second.
WINDOW_COLOR = ("#F2F4F8", "#101116")
PANEL_COLOR = ("#FFFFFF", "#191A21")
PREVIEW_COLOR = ("#E9ECF2", "#0B0C10")
TEXT_COLOR = ("#171923", "#F4F4F6")
MUTED_COLOR = ("#747987", "#989BA8")
BORDER_COLOR = ("#E1E4EA", "#292A33")
ACCENT_COLOR = ("#D71920", "#E02B32")


class DotConverter(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Dot Studio")
        self.geometry("1120x740")
        self.minsize(900, 620)
        self.configure(fg_color=WINDOW_COLOR)

        self.source_image = None
        self.source_path = None
        self.preview_image = None

        self.dot_color = "#FFFFFF"
        self.background_color = "#000000"
        self.spacing = tk.DoubleVar(value=12)
        self.max_dot_size = tk.DoubleVar(value=5)

        self.build_interface()

        # Apply the Windows glass effect after the window is created.
        self.after(450, self.enable_glass_effect)

    def build_interface(self):
        self.grid_columnconfigure(0, minsize=310)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.build_preview_area()

    def build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            width=310,
            corner_radius=0,
            fg_color=PANEL_COLOR,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="DOT STUDIO",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=TEXT_COLOR,
        ).pack(anchor="w", padx=24, pady=(28, 2))

        ctk.CTkLabel(
            sidebar,
            text="Turn a photo into a dotted image",
            font=ctk.CTkFont(size=12),
            text_color=MUTED_COLOR,
        ).pack(anchor="w", padx=24, pady=(0, 24))

        ctk.CTkButton(
            sidebar,
            text="＋   Open Photo",
            height=44,
            corner_radius=12,
            fg_color=ACCENT_COLOR,
            hover_color=("#B9141B", "#C92128"),
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.open_image,
        ).pack(fill="x", padx=24)

        self.file_label = ctk.CTkLabel(
            sidebar,
            text="No photo selected",
            text_color=MUTED_COLOR,
            font=ctk.CTkFont(size=11),
            anchor="w",
        )
        self.file_label.pack(fill="x", padx=24, pady=(8, 20))

        self.add_separator(sidebar)

        ctk.CTkLabel(
            sidebar,
            text="DOT SETTINGS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=MUTED_COLOR,
        ).pack(anchor="w", padx=24, pady=(18, 12))

        self.spacing_value = ctk.CTkLabel(
            sidebar,
            text="12 px",
            text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=11),
        )
        self.add_slider(
            sidebar,
            "Dot Spacing",
            self.spacing,
            4,
            32,
            self.spacing_value,
        )

        self.size_value = ctk.CTkLabel(
            sidebar,
            text="5 px",
            text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=11),
        )
        self.add_slider(
            sidebar,
            "Maximum Dot Size",
            self.max_dot_size,
            1,
            14,
            self.size_value,
        )

        self.add_separator(sidebar)

        ctk.CTkLabel(
            sidebar,
            text="COLORS",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=MUTED_COLOR,
        ).pack(anchor="w", padx=24, pady=(18, 12))

        self.dot_color_button = ctk.CTkButton(
            sidebar,
            text=f"Dot Color   {self.dot_color}",
            anchor="w",
            height=38,
            fg_color=PREVIEW_COLOR,
            hover_color=BORDER_COLOR,
            text_color=TEXT_COLOR,
            command=self.choose_dot_color,
        )
        self.dot_color_button.pack(fill="x", padx=24, pady=(0, 8))

        self.background_color_button = ctk.CTkButton(
            sidebar,
            text=f"Background   {self.background_color}",
            anchor="w",
            height=38,
            fg_color=PREVIEW_COLOR,
            hover_color=BORDER_COLOR,
            text_color=TEXT_COLOR,
            command=self.choose_background_color,
        )
        self.background_color_button.pack(fill="x", padx=24)

        self.add_separator(sidebar)

        ctk.CTkLabel(
            sidebar,
            text="APPEARANCE",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=MUTED_COLOR,
        ).pack(anchor="w", padx=24, pady=(18, 10))

        self.theme_picker = ctk.CTkSegmentedButton(
            sidebar,
            values=["Light", "Dark"],
            command=self.change_theme,
            selected_color=ACCENT_COLOR,
            selected_hover_color=("#B9141B", "#C92128"),
        )
        self.theme_picker.pack(fill="x", padx=24)
        self.theme_picker.set("Dark")

        ctk.CTkButton(
            sidebar,
            text="Save PNG",
            height=46,
            corner_radius=12,
            fg_color=TEXT_COLOR,
            hover_color=("#D9DCE3", "#30313A"),
            text_color=WINDOW_COLOR,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.save_image,
        ).pack(side="bottom", fill="x", padx=24, pady=24)

    def build_preview_area(self):
        area = ctk.CTkFrame(self, fg_color="transparent")
        area.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        area.grid_rowconfigure(1, weight=1)
        area.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(area, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Preview",
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color=TEXT_COLOR,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="PNG",
            width=52,
            height=28,
            corner_radius=8,
            fg_color=PANEL_COLOR,
            text_color=MUTED_COLOR,
            font=ctk.CTkFont(size=11, weight="bold"),
        ).grid(row=0, column=1, sticky="e")

        self.preview_frame = ctk.CTkFrame(
            area,
            corner_radius=18,
            fg_color=PREVIEW_COLOR,
            border_width=1,
            border_color=BORDER_COLOR,
        )
        self.preview_frame.grid(row=1, column=0, sticky="nsew")
        self.preview_frame.grid_rowconfigure(0, weight=1)
        self.preview_frame.grid_columnconfigure(0, weight=1)

        self.preview_label = ctk.CTkLabel(
            self.preview_frame,
            text="Open a photo to preview the result",
            text_color=MUTED_COLOR,
            font=ctk.CTkFont(size=14),
        )
        self.preview_label.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=16,
            pady=16,
        )

    def add_separator(self, parent):
        ctk.CTkFrame(
            parent,
            height=1,
            fg_color=BORDER_COLOR,
        ).pack(fill="x", padx=24, pady=4)

    def add_slider(self, parent, title, variable, minimum, maximum, value_label):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=24)

        ctk.CTkLabel(
            row,
            text=title,
            text_color=TEXT_COLOR,
            font=ctk.CTkFont(size=12),
        ).pack(side="left")

        value_label.pack(side="right")

        ctk.CTkSlider(
            parent,
            from_=minimum,
            to=maximum,
            variable=variable,
            command=self.update_preview,
            progress_color=ACCENT_COLOR,
            button_color=ACCENT_COLOR,
            button_hover_color=("#B9141B", "#C92128"),
        ).pack(fill="x", padx=24, pady=(4, 14))

    def change_theme(self, selected_theme):
        mode = "light" if selected_theme == "Light" else "dark"
        ctk.set_appearance_mode(mode)
        self.after(100, self.enable_glass_effect)

    def enable_glass_effect(self):
        if os.name != "nt":
            return

        try:
            self.attributes("-alpha", 0.97)

            class AccentPolicy(ctypes.Structure):
                _fields_ = [
                    ("AccentState", ctypes.c_int),
                    ("AccentFlags", ctypes.c_int),
                    ("GradientColor", ctypes.c_uint),
                    ("AnimationId", ctypes.c_int),
                ]

            class CompositionData(ctypes.Structure):
                _fields_ = [
                    ("Attribute", ctypes.c_int),
                    ("Data", ctypes.POINTER(AccentPolicy)),
                    ("SizeOfData", ctypes.c_size_t),
                ]

            if ctk.get_appearance_mode() == "Dark":
                tint = 0xCC191A22
            else:
                tint = 0xCCF4F5F8

            policy = AccentPolicy(
                4,  # Acrylic blur
                2,
                tint,
                0,
            )

            data = CompositionData(
                19,  # WCA_ACCENT_POLICY
                ctypes.pointer(policy),
                ctypes.sizeof(policy),
            )

            user32 = ctypes.WinDLL("user32", use_last_error=True)
            set_composition = user32.SetWindowCompositionAttribute
            set_composition.argtypes = [
                wintypes.HWND,
                ctypes.POINTER(CompositionData),
            ]
            set_composition.restype = wintypes.BOOL

            set_composition(
                wintypes.HWND(self.winfo_id()),
                ctypes.byref(data),
            )

        except (AttributeError, OSError, tk.TclError):
            # Keep subtle transparency if Acrylic is unavailable.
            try:
                self.attributes("-alpha", 0.97)
            except tk.TclError:
                pass

    def open_image(self):
        filename = filedialog.askopenfilename(
            title="Select a Photo",
            filetypes=[
                ("Images", "*.png *.jpg *.jpeg *.webp *.bmp"),
                ("All Files", "*.*"),
            ],
        )

        if not filename:
            return

        try:
            with Image.open(filename) as image:
                self.source_image = ImageOps.exif_transpose(image).convert("RGB")

            self.source_path = Path(filename)
            self.file_label.configure(text=self.source_path.name)
            self.update_preview()

        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Error",
                f"Could not open photo:\n{error}",
            )

    def choose_dot_color(self):
        color = colorchooser.askcolor(
            color=self.dot_color,
            title="Dot Color",
        )[1]

        if color:
            self.dot_color = color
            self.dot_color_button.configure(
                text=f"Dot Color   {color.upper()}"
            )
            self.update_preview()

    def choose_background_color(self):
        color = colorchooser.askcolor(
            color=self.background_color,
            title="Background Color",
        )[1]

        if color:
            self.background_color = color
            self.background_color_button.configure(
                text=f"Background   {color.upper()}"
            )
            self.update_preview()

    def make_dot_image(self, for_preview=False):
        source = self.source_image
        scale = 1.0

        # Use a smaller image for a responsive preview.
        if for_preview:
            scale = min(900 / source.width, 620 / source.height, 1.0)

            if scale < 1:
                new_size = (
                    max(1, round(source.width * scale)),
                    max(1, round(source.height * scale)),
                )
                source = source.resize(new_size, Image.Resampling.LANCZOS)

        spacing = max(4, round(self.spacing.get() * scale))
        max_radius = min(self.max_dot_size.get() * scale, spacing / 2)

        brightness_image = source.convert("L")
        brightness_pixels = brightness_image.load()

        result = Image.new("RGB", source.size, self.background_color)
        draw = ImageDraw.Draw(result)

        hex_color = self.dot_color.lstrip("#")
        dot_rgb = tuple(
            int(hex_color[index:index + 2], 16)
            for index in (0, 2, 4)
        )

        # Sample each grid cell and draw a dot at its center.
        for y in range(spacing // 2, source.height, spacing):
            for x in range(spacing // 2, source.width, spacing):
                brightness = brightness_pixels[x, y] / 255
                radius = max_radius * (1 - brightness)

                # Dark image areas get larger dots.
                if radius >= 0.45:
                    radius = max(1, round(radius))
                    draw.ellipse(
                        (x - radius, y - radius, x + radius, y + radius),
                        fill=dot_rgb,
                    )

        return result

    def update_preview(self, _value=None):
        self.spacing_value.configure(
            text=f"{round(self.spacing.get())} px"
        )
        self.size_value.configure(
            text=f"{round(self.max_dot_size.get())} px"
        )

        if self.source_image is None:
            return

        try:
            result = self.make_dot_image(for_preview=True)
            self.preview_image = ctk.CTkImage(
                light_image=result,
                dark_image=result,
                size=result.size,
            )
            self.preview_label.configure(
                image=self.preview_image,
                text="",
            )
        except (OSError, ValueError) as error:
            messagebox.showerror("Processing Error", str(error))

    def save_image(self):
        if self.source_image is None:
            messagebox.showinfo("No Photo", "Open a photo first.")
            return

        filename = filedialog.asksaveasfilename(
            title="Save Result",
            initialfile=f"{self.source_path.stem}_dots.png",
            defaultextension=".png",
            filetypes=[("PNG", "*.png")],
        )

        if not filename:
            return

        try:
            self.make_dot_image().save(filename, format="PNG")
            messagebox.showinfo("Done", "Image saved.")
        except OSError as error:
            messagebox.showerror(
                "Error",
                f"Could not save PNG:\n{error}",
            )


if __name__ == "__main__":
    app = DotConverter()
    app.mainloop()