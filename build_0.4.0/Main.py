import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import os
import sys

# Files
import compression
import settings


# Read README.txt
def resource_path(filename):
    return os.path.join(DATA_DIR, filename)

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
SONICROM_DIR = os.path.dirname(BUILD_DIR)

DATA_DIR = os.path.join(BUILD_DIR, "data")
README_PATH = os.path.join(SONICROM_DIR, "README.txt")


class Sonic3Editor:
    def __init__(self, root):
        self.root = root
        self.root.iconbitmap(resource_path("logo.ico"))

        self.version = "0.4.0"
        self.root.title(f"SonicROM v{self.version}")
        self.root.geometry("1000x700")

        settings.load_settings()

        self.filename = None
        self.rom_data = b""
        self.offset = 0
        self.selected_tool = "Pencil"
        self.selected_color = 1
        self.format_var = tk.StringVar(value="Kosinski")

        self.build_ui()   # <-- Build the main window first

        # <-- Then check if this is the first run
        if (
                settings.config.getboolean("General", "FirstRun")
                or
                settings.config.getboolean("General", "ShowWelcome")
        ):
            self.show_welcome()

    def show_welcome(self):


        win = tk.Toplevel(self.root)

        win.transient(self.root)
        win.grab_set()

        win.lift()
        win.focus_force()

        win.attributes("-topmost", True)
        win.after(100, lambda: win.attributes("-topmost", False))

        win.title("Welcome!")
        win.geometry("700x600")
        win.resizable(False, False)

        win.transient(self.root)
        win.grab_set()

        ttk.Label(
            win,
            text="Welcome to SonicROM!",
            font=("Segoe UI", 16, "bold")
        ).pack(pady=(10,2))

        ttk.Label(
            win,
            text=f"Version {self.version}",
            font=("Segoe UI", 12)
        ).pack()

        text = tk.Text(
            win,
            width=58,
            height=20,
            wrap="word",
            relief="flat"
        )

        text.pack(padx=12, pady=10)

        try:
            with open(README_PATH, "r", encoding="utf-8") as f:
                readme_text = f.read()

            text.insert(
                "1.0",
                readme_text,
                "center"
            )

        except Exception as e:
            text.insert(
            "1.0",
            f"Could not load README.txt\n\n{e}",
            "center"
        )

        text.tag_configure("center", justify="center")
        text.tag_add("center", "1.0", "end")

        text.config(state="disabled")

        show = tk.BooleanVar(value=True)

        ttk.Checkbutton(
            win,
            text="Show this window next time",
            variable=show
        ).pack()

        def close():
            settings.config["General"]["FirstRun"] = "False"
            settings.config["General"]["ShowWelcome"] = str(show.get())
            settings.save_settings()
            win.destroy()

        ttk.Button(
            win,
            text="OK",
            command=close
        ).pack(pady=10)

    # =========================
    # UI
    # =========================

    def build_ui(self):

        # -------------------------
        # TOP BAR
        # -------------------------

        top = ttk.Frame(self.root)
        top.pack(fill="x", padx=8, pady=8)

        ttk.Button(
            top,
            text="Load ROM",
            command=self.open_rom
        ).pack(side="left", padx=4)

        ttk.Button(
            top,
            text='Load Palette',
            command=self.load_palette_dialog
        ).pack(side='left', padx=4)

        ttk.Button(
            top,
            text="Save ROM",
            command=self.save_rom
        ).pack(side="left", padx=4)

        ttk.Button(
            top,
            text='Scan ROM',
            command=self.scan_kosinski
        ).pack(side='left', padx=4)

        ttk.Button(
            top,
            text='Scan Palettes',
            command=self.scan_palettes
        ).pack(side='left', padx=4)

        ttk.Button(
            top,
            text="Decompress Chunk",
            command=self.decompress_chunk
        ).pack(side="left", padx=4)

        ttk.Button(
            top,
            text="Compress Chunk",
            command=self.compress_chunk
        ).pack(side="left", padx=4)

        ttk.Button(
            top,
            text="<- Prev Chunk",
            command=self.prev_offset
        ).pack(side="left", padx=4)

        ttk.Button(
            top,
            text="Next Chunk ->",
            command=self.next_offset
        ).pack(side="left", padx=4)

        # -------------------------
        # OFFSET / FORMAT BAR
        # -------------------------

        jump = ttk.Frame(self.root)
        jump.pack(fill="x", padx=8, pady=2)

        ttk.Label(
            jump,
            text="Jump to Offset:"
        ).pack(side="left", padx=4)

        self.offset_entry = ttk.Entry(jump, width=12)
        self.offset_entry.pack(side="left", padx=4)

        ttk.Button(
            jump,
            text="Jump",
            command=self.jump_offset
        ).pack(side="left", padx=4)

        ttk.Label(
            jump,
            text="Format:"
        ).pack(side="left", padx=(12, 4))

        ttk.Combobox(
            jump,
            textvariable=self.format_var,
            values=["Kosinski", "Nemesis", "Enigma", "Auto"],
            width=10,
            state="readonly"
        ).pack(side="left", padx=4)

        ttk.Label(
            jump,
            text="Game:"
        ).pack(side="left", padx=(12, 4))

        self.system_var = tk.StringVar(value="S3")

        ttk.Combobox(
            jump,
            textvariable=self.system_var,
            values=["S3", "S&K", "S3&K"],
            width=8,
            state="readonly"
        ).pack(side="left", padx=8)

        # -------------------------
        # TOOLS
        # -------------------------

        tools = ttk.LabelFrame(self.root, text="Editing Tools:")
        tools.pack(fill="x", padx=8, pady=4)

        for label in [
            "Pencil",
            "Line",
            "Rectangle",
            "Fill",
            "Color Picker",
            "Selection",
            "Zoom"
        ]:
            ttk.Button(
                tools,
                text=label,
                command=lambda l=label: self.select_tool(l)
            ).pack(side="left", padx=6, pady=4)

        # -------------------------
        # MAIN VIEWER
        # -------------------------

        viewer = ttk.Frame(self.root)
        viewer.pack(fill="both", expand=True, padx=8, pady=8)

        # LEFT = ROM VIEW
        self.canvas = tk.Canvas(
            viewer,
            bg="white"
        )
        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        # RIGHT = PREVIEW
        self.preview_canvas = tk.Canvas(
            viewer,
            bg="#d0d0d0",
            width=350
        )
        self.preview_canvas.pack(
            side="right",
            fill="y"
        )

        self.canvas.bind("<Button-1>", self.canvas_click)

        # -------------------------
        # STATUS BAR
        # -------------------------

        self.status = tk.StringVar(value="Ready")

        ttk.Label(
            self.root,
            textvariable=self.status
        ).pack(fill="x", padx=8, pady=(0, 8))

    # =========================
    # ROM HANDLING
    # =========================

    def detect_rom_type(self):

        size = len(self.rom_data)

        if size < 0x300000:
            self.system_var.set("S3")

        elif size < 0x400000:
            self.system_var.set("S&K")

        else:
            self.system_var.set("S3&K")

    def open_rom(self):

        file = filedialog.askopenfilename(
            filetypes=[
                ("ROM Formats", "*.bin *.md *.gen"),
                ("All files", "*.*")
            ]
        )

        if not file:
            return

        self.filename = file

        with open(file, "rb") as f:
            self.rom_data = bytearray(f.read())

        self.detect_rom_type()

        self.status.set(
            f"Loaded {os.path.basename(file)} "
            f"({len(self.rom_data)} bytes)"
        )

        self.draw_tiles()

    def save_rom(self):

        if not self.rom_data:
            messagebox.showinfo("Info", "No ROM loaded.")
            return

        out = filedialog.asksaveasfilename(
            defaultextension=".bin"
        )

        if not out:
            return

        with open(out, "wb") as f:
            f.write(self.rom_data)

        self.status.set(f"Saved {out}")

    # =========================
    # DRAWING
    # =========================

    def get_palette(self):

        return [
            "#000000",
            "#202020",
            "#404040",
            "#606060",
            "#808080",
            "#A0A0A0",
            "#C0C0C0",
            "#E0E0E0",
            "#FF0000",
            "#00FF00",
            "#0000FF",
            "#FFFF00",
            "#FF00FF",
            "#00FFFF",
            "#FFA000",
            "#FFFFFF"
        ]

    def draw_tiles(self):

        self.canvas.delete("all")

        if not self.rom_data:
            return

        if hasattr(self, 'palette'):
            shades = self.palette
        else:
            shades = [
            '#000000','#202020','#404040','#606060',
            '#808080','#A0A0A0','#C0C0C0','#E0E0E0',
            '#FF0000','#00FF00','#0000FF','#FFFF00',
            '#FF00FF','#00FFFF','#FFA000','#FFFFFF'
        ]

        tile_size = 16
        cols = 8

        start = self.offset

        for t in range(64):

            tx = (t % cols) * (tile_size * 2)
            ty = (t // cols) * (tile_size * 2)

            tile_offset = start + (t * 32)

            if tile_offset + 32 >= len(self.rom_data):
                continue

            for y in range(8):
                for x in range(8):

                    px = tx + x * 4
                    py = ty + y * 4

                    index = tile_offset + ((y * 4) + (x // 2))

                    if index >= len(self.rom_data):
                        continue

                    val = self.rom_data[index]

                    color = (
                        (val >> 4) & 0xF
                        if x % 2 == 0
                        else val & 0xF
                    )

                    self.canvas.create_rectangle(
                        px,
                        py,
                        px + 4,
                        py + 4,
                        fill=shades[color],
                        outline=""
                    )

        self.status.set(
            f"Viewing offset 0x{self.offset:06X}"
        )

    def draw_preview(self):

        self.preview_canvas.delete("all")

        if not self.preview_data:
            return

        if hasattr(self, 'palette'):
            shades = self.palette
        else:
            shades = [
                '#000000','#202020','#404040','#606060',
                '#808080','#A0A0A0','#C0C0C0','#E0E0E0',
                '#FF0000','#00FF00','#0000FF','#FFFF00',
                '#FF00FF','#00FFFF','#FFA000','#FFFFFF'
            ]

        tile_size = 16
        cols = 8

        for t in range(64):

            tx = (t % cols) * (tile_size * 2)
            ty = (t // cols) * (tile_size * 2)

            tile_offset = t * 32

            if tile_offset + 32 >= len(self.preview_data):
                continue

            for y in range(8):
                for x in range(8):

                    px = tx + x * 4
                    py = ty + y * 4

                    index = tile_offset + ((y * 4) + (x // 2))

                    if index >= len(self.preview_data):
                        continue

                    val = self.preview_data[index]

                    color = (
                        (val >> 4) & 0xF
                        if x % 2 == 0
                        else val & 0xF
                    )

                    self.preview_canvas.create_rectangle(
                        px,
                        py,
                        px + 4,
                        py + 4,
                        fill=shades[color],
                        outline=""
                    )

    # =========================
    # NAVIGATION
    # =========================

    def prev_offset(self):

        self.offset = max(0, self.offset - 2048)

        self.draw_tiles()

    def next_offset(self):

        self.offset += 2048

        if self.offset >= len(self.rom_data):
            self.offset = max(0, len(self.rom_data) - 2048)

        self.draw_tiles()

    def jump_offset(self):

        try:
            text = self.offset_entry.get().strip()

            if text.lower().startswith("0x"):
                new_offset = int(text, 16)
            else:
                new_offset = int(text)

            if new_offset < 0:
                raise ValueError("Offset below zero.")

            if new_offset >= len(self.rom_data):
                raise ValueError("Offset outside ROM size.")

            self.offset = new_offset

            self.draw_tiles()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # =========================
    # TOOLS
    # =========================

    def select_tool(self, tool):

        self.selected_tool = tool

        self.status.set(
            f"Selected tool: {tool}"
        )

    def canvas_click(self, event):

        self.status.set(
            f"{self.selected_tool} used at "
            f"({event.x}, {event.y})"
        )

    # =========================
    # COMPRESSION
    # =========================

    def decompress_chunk(self):

        if not self.rom_data:
            messagebox.showinfo(
                "Info",
                "Load a ROM first."
            )
            return

        try:

            fmt = self.format_var.get()

            chunk = self.rom_data[self.offset:]

            if fmt == "Kosinski":
                data = compression.kosinski_decompress(chunk)

            elif fmt == "Nemesis":
                data = compression.nemesis_decompress(chunk)

            elif fmt == "Enigma":
                data = compression.enigma_decompress(chunk)

            else:
                data = compression.kosinski_decompress(chunk)

            if not data or len(data) < 256:
                messagebox.showwarning(
                    "Warning",
                    "Decompression returned too little data."
                )
                return

            self.preview_data = bytearray(data)

            self.draw_preview()

            self.status.set(
                f"Decompressed ({fmt}) "
                f"→ {len(data)} bytes"
            )

        except Exception as e:

            messagebox.showerror(
                "Decompression Error",
                str(e)
            )

    def compress_chunk(self):

        messagebox.showinfo(
            "Compression",
            "Compression support coming soon."
        )

    def load_palette(self, offset):
        self.palette = []

        if offset + 32 > len(self.rom_data):
            raise Exception('Palette offset is outside ROM.')

        for i in range(16):

            pos = offset + (i * 2)

            value = (
                    (self.rom_data[pos] << 8) |
                    self.rom_data[pos + 1]
            )

            r = ((value >> 1) & 0x7) * 36
            g = ((value >> 5) & 0x7) * 36
            b = ((value >> 9) & 0x7) * 36

            self.palette.append(
                f'#{r:02X}{g:02X}{b:02X}'
            )

        print(self.palette)

    def load_palette_dialog(self):
        try:
            text = self.offset_entry.get().strip()

            if text == '':
                messagebox.showerror(
                'Palette Error',
                'Enter an offset first.'
                )
                return

            if text.lower().startswith('0x'):
                off = int(text, 16)
            else:
                off = int(text)

            self.load_palette(off)

            self.draw_tiles()

            if hasattr(self, 'preview_data'):
                self.draw_preview()

            self.status.set(
                f'Loaded palette from 0x{off:X}'
            )

        except Exception as e:
            messagebox.showerror(
            'Palette Error',
                str(e)
            )

    def scan_kosinski(self):
        if not self.rom_data:
            messagebox.showinfo('Info', 'Load a ROM first.')
            return

        found = []

        for off in range(0, len(self.rom_data), 0x800):

            self.status.set('Scanning ROM...')
            self.root.update()

            try:
                chunk = self.rom_data[off:off+0x4000]

                data = compression.kosinski_decompress(
                    chunk,
                    max_output=0x1000
                )

                unique_bytes = len(set(data))

                if len(data) > 0x200 and unique_bytes > 16:
                    found.append(off)

            except:
                pass

        if found:
            result = '\n'.join(hex(x) for x in found[:20])

            self.status.set('Scan complete.')

            messagebox.showinfo(
                'Scan Complete',
                f'Possible compressed offsets:\n\n{result}'
            )

        else:
            messagebox.showwarning(
               'Nothing Found',
              'No likely Kosinski data found.'
            )


    def scan_palettes(self):

        if not self.rom_data:
            return

        found = []

        for off in range(0, len(self.rom_data) - 32, 0x20):

            colors = []

            for i in range(16):

                pos = off + (i * 2)

                value = (
                        (self.rom_data[pos] << 8) |
                        self.rom_data[pos + 1]
                )

                if value != 0:
                    colors.append(value)

            unique = len(set(colors))

            if len(colors) >= 8 and unique >= 4:
                found.append(off)

        if found:
            result = '\n'.join(hex(x) for x in found[:40])

            messagebox.showinfo(
                'Palette Scan',
                result
            )

        else:
            messagebox.showinfo(
                'Palette Scan',
                'No palettes found.'
            )

        self.palette_offset = off
        self.status.set(
            f'Palette: 0x{self.palette_offset:X}'
        )
# =========================
# START
# =========================

if __name__ == '__main__':
    root = tk.Tk()

    # --- ADD THIS PATCH TO FIX THE KOSINSKI BUG ---
    import threading
    original_kosinski = compression.kosinski_decompress

    def safe_kosinski_wrapper(*args, **kwargs):
        result = []
        error = []

        def worker():
            try:
                result.append(original_kosinski(*args, **kwargs))
            except Exception as e:
                error.append(e)

        # Force the original function to run in a separate background thread
        t = threading.Thread(target=worker)
        t.start()

        # Keep the Tkinter window processing events while the thread works
        while t.is_alive():
            root.update()

        if error:
            raise error[0]
        return result[0]

    # Dynamically inject the fix into the application
    compression.kosinski_decompress = safe_kosinski_wrapper
    # ------------------------------------------------

    app = Sonic3Editor(root)

    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass

