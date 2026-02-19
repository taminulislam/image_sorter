"""
Image Sorter - A simple GUI application to sort images by keeping or deleting them.

Usage:
    python image_sorter.py

Controls:
    'A' or Left Click  - Keep the current image and move to the next
    'L' or Right Click - Delete the current image from disk and move to the next
    Escape             - Return to home page
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


class ImageSorter:
    SUPPORTED_FORMATS = ('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Image Sorter")
        self.root.configure(bg='#1a1a1a')

        # Start maximized
        self.root.state('zoomed')

        self.images = []
        self.current_index = 0
        self.total_images = 0  # Track original total
        self.processed_count = 0  # Track how many images processed
        self.photo = None  # Keep reference to prevent garbage collection

        # Create main frame
        self.main_frame = tk.Frame(self.root, bg='#1a1a1a')
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # === HOME PAGE WIDGETS ===
        self.home_frame = tk.Frame(self.main_frame, bg='#1a1a1a')

        self.title_label = tk.Label(
            self.home_frame,
            text="Image Sorter",
            font=('Arial', 32, 'bold'),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        self.title_label.pack(pady=(150, 20))

        self.subtitle_label = tk.Label(
            self.home_frame,
            text="'A' or Left Click = Keep  |  'L' or Right Click = Delete",
            font=('Arial', 14),
            fg='#888888',
            bg='#1a1a1a'
        )
        self.subtitle_label.pack(pady=(0, 50))

        self.import_button = tk.Button(
            self.home_frame,
            text="Import Folder",
            font=('Arial', 16),
            fg='#ffffff',
            bg='#4a4a4a',
            activebackground='#5a5a5a',
            activeforeground='#ffffff',
            relief=tk.FLAT,
            padx=40,
            pady=15,
            cursor='hand2',
            command=self.select_folder
        )
        self.import_button.pack(pady=20)

        # === SORTING PAGE WIDGETS ===
        self.sorting_frame = tk.Frame(self.main_frame, bg='#1a1a1a')

        # Progress label at top (large and prominent)
        self.progress_var = tk.StringVar()
        self.progress_label = tk.Label(
            self.sorting_frame,
            textvariable=self.progress_var,
            font=('Arial', 18, 'bold'),
            fg='#00ff88',
            bg='#1a1a1a'
        )
        self.progress_label.pack(pady=10)

        # Instructions label
        self.instructions = tk.Label(
            self.sorting_frame,
            text="'A' or Left Click = Keep  |  'L' or Right Click = Delete  |  Escape = Back to Home",
            font=('Arial', 11),
            fg='#888888',
            bg='#1a1a1a'
        )
        self.instructions.pack(pady=5)

        # Image display canvas
        self.canvas = tk.Canvas(self.sorting_frame, bg='#1a1a1a', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Status bar at bottom (filename)
        self.status_var = tk.StringVar()
        self.status_bar = tk.Label(
            self.sorting_frame,
            textvariable=self.status_var,
            font=('Arial', 11),
            fg='#cccccc',
            bg='#2a2a2a',
            anchor='center',
            pady=5
        )
        self.status_bar.pack(fill=tk.X)

        # Bind mouse events to canvas
        self.canvas.bind('<Button-1>', self.keep_image)
        self.canvas.bind('<Button-3>', self.delete_image)

        # Bind resize event
        self.canvas.bind('<Configure>', self.on_resize)

        # Bind escape key to go back to home
        self.root.bind('<Escape>', lambda e: self.show_home())
        
        # Bind keyboard shortcuts for keep and delete
        self.root.bind('a', self.keep_image)
        self.root.bind('A', self.keep_image)
        self.root.bind('l', self.delete_image)
        self.root.bind('L', self.delete_image)

        # Show home page initially
        self.show_home()

    def show_home(self):
        """Show the home page with import button."""
        self.sorting_frame.pack_forget()
        self.home_frame.pack(fill=tk.BOTH, expand=True)
        self.root.title("Image Sorter")

    def show_sorting_page(self):
        """Show the sorting page."""
        self.home_frame.pack_forget()
        self.sorting_frame.pack(fill=tk.BOTH, expand=True)

    def select_folder(self):
        """Open folder selection dialog."""
        folder_path = filedialog.askdirectory(
            title="Select folder containing images"
        )

        if not folder_path:
            return  # User cancelled, stay on home page

        self.load_images(folder_path)

        if not self.images:
            messagebox.showinfo("Info", "No images found in the selected folder.")
            return  # Stay on home page

        self.show_sorting_page()
        self.show_image()

    def load_images(self, folder_path):
        """Scan folder for image files."""
        self.images = []
        self.folder_path = folder_path

        for filename in os.listdir(folder_path):
            if filename.lower().endswith(self.SUPPORTED_FORMATS):
                full_path = os.path.join(folder_path, filename)
                if os.path.isfile(full_path):
                    self.images.append(full_path)

        # Sort for consistent ordering
        self.images.sort()
        self.current_index = 0
        self.total_images = len(self.images)
        self.processed_count = 0

    def show_image(self):
        """Display the current image on the canvas."""
        if self.current_index >= len(self.images):
            self.finish()
            return

        image_path = self.images[self.current_index]

        # Update progress (processed / total)
        self.progress_var.set(f"{self.processed_count + 1} / {self.total_images}")

        # Update status bar with filename
        filename = os.path.basename(image_path)
        remaining = len(self.images) - self.current_index
        self.status_var.set(f"{filename}  |  {remaining} remaining")
        self.root.title(f"Image Sorter - {self.processed_count + 1}/{self.total_images}")

        # Load and display image
        try:
            self.display_image(image_path)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image:\n{image_path}\n\n{e}")
            self.next_image()

    def display_image(self, image_path):
        """Load and display image scaled to fit the canvas."""
        # Get canvas dimensions
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        if canvas_width <= 1 or canvas_height <= 1:
            # Canvas not ready yet, schedule retry
            self.root.after(50, lambda: self.display_image(image_path))
            return

        # Load image
        image = Image.open(image_path)

        # Handle animated GIFs - just show first frame
        if hasattr(image, 'n_frames') and image.n_frames > 1:
            image.seek(0)

        # Calculate scaling to fit canvas while maintaining aspect ratio
        img_width, img_height = image.size

        scale_w = canvas_width / img_width
        scale_h = canvas_height / img_height
        scale = min(scale_w, scale_h)

        new_width = int(img_width * scale)
        new_height = int(img_height * scale)

        # Resize image
        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Convert to PhotoImage
        self.photo = ImageTk.PhotoImage(image)

        # Clear canvas and display image centered
        self.canvas.delete("all")
        x = canvas_width // 2
        y = canvas_height // 2
        self.canvas.create_image(x, y, anchor=tk.CENTER, image=self.photo)

    def on_resize(self, event):
        """Handle window resize by redisplaying current image."""
        if self.images and self.current_index < len(self.images):
            # Small delay to avoid too many redraws
            if hasattr(self, '_resize_after_id'):
                self.root.after_cancel(self._resize_after_id)
            self._resize_after_id = self.root.after(100, self.show_image)

    def keep_image(self, event):
        """Left click handler - keep image and move to next."""
        self.processed_count += 1
        self.next_image()

    def delete_image(self, event):
        """Right click handler - delete image file and move to next."""
        if self.current_index >= len(self.images):
            return

        image_path = self.images[self.current_index]

        try:
            os.remove(image_path)
            self.processed_count += 1
            # Remove from list so indices stay correct
            self.images.pop(self.current_index)
            # Don't increment index since we removed current item
            self.show_image()
        except Exception as e:
            messagebox.showerror("Error", f"Could not delete image:\n{image_path}\n\n{e}")
            self.next_image()

    def next_image(self):
        """Advance to next image or finish if done."""
        self.current_index += 1
        self.show_image()

    def finish(self):
        """Show completion message and return to home page."""
        kept = len(self.images)
        deleted = self.total_images - kept
        messagebox.showinfo(
            "Folder Complete",
            f"All done!\n\nTotal: {self.total_images}\nKept: {kept}\nDeleted: {deleted}"
        )
        self.images = []
        self.current_index = 0
        self.show_home()

    def run(self):
        """Start the application."""
        self.root.mainloop()


if __name__ == "__main__":
    app = ImageSorter()
    app.run()
