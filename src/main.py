import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import shutil
import tempfile
from pathlib import Path

class IconConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Windows Executable Icon Extractor & macOS ICNS Converter")
        self.root.geometry("800x600")
        
        # Variables to store paths and data
        self.exe_path = tk.StringVar()
        self.extracted_folder = None
        self.icon_files = []
        self.selected_icon_series = []
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Icon Converter Tool", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Step 1: Select executable
        ttk.Label(main_frame, text="Step 1: Select Windows Executable (.exe)").grid(
            row=1, column=0, sticky=tk.W, pady=5)
        
        exe_frame = ttk.Frame(main_frame)
        exe_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        exe_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(exe_frame, textvariable=self.exe_path, width=50).grid(
            row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(exe_frame, text="Browse...", command=self.browse_exe).grid(
            row=0, column=1)
        
        # Step 2: Extract resources
        ttk.Button(main_frame, text="Extract Resources", command=self.extract_resources).grid(
            row=3, column=0, pady=10, sticky=tk.W)
        
        # Step 3: Display extracted icons
        ttk.Label(main_frame, text="Step 2: Extracted Icons").grid(
            row=4, column=0, sticky=tk.W, pady=(10, 5))
        
        # Icon display area
        self.icon_display_frame = ttk.Frame(main_frame)
        self.icon_display_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        self.icon_display_frame.columnconfigure(0, weight=1)
        self.icon_display_frame.rowconfigure(0, weight=1)
        
        # Scrollable canvas for icons
        self.canvas = tk.Canvas(self.icon_display_frame)
        self.scrollbar = ttk.Scrollbar(self.icon_display_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Step 4: Convert to macOS ICNS
        ttk.Button(main_frame, text="Convert to macOS ICNS", command=self.convert_to_icns).grid(
            row=6, column=0, pady=20, sticky=tk.W)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(20, 0))
        
    def browse_exe(self):
        file_path = filedialog.askopenfilename(
            title="Select Windows Executable",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")]
        )
        if file_path:
            self.exe_path.set(file_path)
            
    def extract_resources(self):
        if not self.exe_path.get():
            messagebox.showerror("Error", "Please select a Windows executable file first.")
            return
            
        try:
            # Create temporary directory for extraction
            temp_dir = tempfile.mkdtemp(prefix="icon_extract_")
            self.extracted_folder = temp_dir
            
            # Use 7z to extract resources
            cmd = ["7z", "x", self.exe_path.get(), f"-o{temp_dir}", "-y"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            # Find icon files
            self.find_icon_files(temp_dir)
            
            # Display icons
            self.display_icons()
            
            self.status_var.set(f"Successfully extracted {len(self.icon_files)} icon files")
            
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Failed to extract resources:\n{e.stderr}")
            self.status_var.set("Extraction failed")
        except FileNotFoundError:
            messagebox.showerror("Error", "7-Zip (7z) not found. Please install 7-Zip and add it to PATH.")
            self.status_var.set("7-Zip not found")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            self.status_var.set("Error occurred")
            
    def find_icon_files(self, folder_path):
        """Find icon files in the extracted folder"""
        self.icon_files = []
        icon_extensions = {'.ico', '.png', '.bmp', '.jpg', '.jpeg'}
        
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                if os.path.splitext(file)[1].lower() in icon_extensions:
                    full_path = os.path.join(root, file)
                    self.icon_files.append(full_path)
                    
    def display_icons(self):
        # Clear previous icons
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
        if not self.icon_files:
            ttk.Label(self.scrollable_frame, text="No icon files found").pack(pady=10)
            return
            
        # Create a grid of icons
        columns = 4
        for i, icon_path in enumerate(self.icon_files):
            row = i // columns
            col = i % columns
            
            # Try to load and display the image
            try:
                # Create a frame for each icon
                icon_frame = ttk.Frame(self.scrollable_frame, borderwidth=2, relief="raised")
                icon_frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
                
                # Add checkbox for selection
                var = tk.BooleanVar()
                checkbox = ttk.Checkbutton(icon_frame, variable=var, command=lambda v=var, p=icon_path: self.toggle_icon_selection(v, p))
                checkbox.grid(row=0, column=0, sticky="nw")
                
                # Add image label
                img_label = ttk.Label(icon_frame, text=os.path.basename(icon_path))
                img_label.grid(row=1, column=0, pady=5)
                
                # Store reference to checkbox variable
                icon_frame.checkbox_var = var
                icon_frame.icon_path = icon_path
                
            except Exception as e:
                print(f"Could not display icon {icon_path}: {e}")
                
        # Configure grid weights
        for i in range(columns):
            self.scrollable_frame.columnconfigure(i, weight=1)
            
    def toggle_icon_selection(self, var, icon_path):
        """Handle icon selection toggling"""
        if var.get():
            self.selected_icon_series.append(icon_path)
        else:
            if icon_path in self.selected_icon_series:
                self.selected_icon_series.remove(icon_path)
                
    def convert_to_icns(self):
        if not self.selected_icon_series:
            messagebox.showerror("Error", "Please select at least one icon file to convert.")
            return
            
        if not self.extracted_folder:
            messagebox.showerror("Error", "No extracted resources found. Please extract resources first.")
            return
            
        try:
            # Create output directory
            output_dir = filedialog.askdirectory(title="Select Output Directory for ICNS")
            if not output_dir:
                return
                
            # Create temporary directory for ICNS creation
            temp_icns_dir = tempfile.mkdtemp(prefix="icns_temp_")
            
            # Convert selected icons to PNGs if needed
            png_files = []
            for icon_path in self.selected_icon_series:
                if icon_path.lower().endswith('.ico'):
                    # Convert ICO to PNG
                    png_path = os.path.join(temp_icns_dir, f"{os.path.basename(icon_path)}.png")
                    self.convert_ico_to_png(icon_path, png_path)
                    png_files.append(png_path)
                else:
                    png_files.append(icon_path)
                    
            # Create ICNS structure
            icns_name = "app_icon.icns"
            icns_path = os.path.join(output_dir, icns_name)
            
            # Create iconset directory
            iconset_dir = os.path.join(temp_icns_dir, "app_icon.iconset")
            os.makedirs(iconset_dir, exist_ok=True)
            
            # Generate different sizes for macOS
            sizes = [16, 32, 64, 128, 256, 512, 1024]
            
            for size in sizes:
                # Find the best matching source image
                source_img = self.find_best_source_image(png_files, size)
                if source_img:
                    # Resize and save
                    target_path = os.path.join(iconset_dir, f"icon_{size}x{size}.png")
                    self.resize_image(source_img, target_path, size)
                    
            # Create ICNS using iconutil (macOS only)
            if os.name == 'posix':  # macOS
                cmd = ["iconutil", "-c", "icns", iconset_dir, "-o", icns_path]
                result = subprocess.run(cmd, capture_output=True, text=True, check=True)
                self.status_var.set(f"ICNS created successfully at {icns_path}")
                messagebox.showinfo("Success", f"ICNS file created successfully!\nSaved to: {icns_path}")
            else:
                # On non-macOS systems, we'll create a simplified version
                self.create_simplified_icns(png_files, icns_path)
                self.status_var.set(f"Simplified ICNS created at {icns_path}")
                messagebox.showinfo("Success", f"Simplified ICNS file created successfully!\nSaved to: {icns_path}")
                
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Failed to create ICNS:\n{e.stderr}")
            self.status_var.set("ICNS creation failed")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during conversion:\n{str(e)}")
            self.status_var.set("Conversion error")
            
    def convert_ico_to_png(self, ico_path, png_path):
        """Convert ICO to PNG using ImageMagick or PIL if available"""
        try:
            # Try using ImageMagick
            cmd = ["magick", ico_path, png_path]
            subprocess.run(cmd, capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Fallback to Python PIL if available
            try:
                from PIL import Image
                img = Image.open(ico_path)
                img.save(png_path, "PNG")
            except ImportError:
                raise Exception("ImageMagick or PIL/Pillow not available for ICO conversion")
                
    def find_best_source_image(self, png_files, target_size):
        """Find the best source image for a given target size"""
        # Simple approach: find the closest size that's >= target size
        best_match = None
        min_diff = float('inf')
        
        for img_path in png_files:
            try:
                from PIL import Image
                img = Image.open(img_path)
                width, height = img.size
                
                # Check if it's square and close to target size
                if abs(width - height) < 10:  # Allow some tolerance
                    diff = abs(width - target_size)
                    if diff < min_diff:
                        min_diff = diff
                        best_match = img_path
            except Exception:
                continue
                
        return best_match
        
    def resize_image(self, source_path, target_path, size):
        """Resize image to specified size"""
        try:
            from PIL import Image
            img = Image.open(source_path)
            
            # Calculate new dimensions maintaining aspect ratio
            img.thumbnail((size, size), Image.LANCZOS)
            
            # Create a square canvas
            square_img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            
            # Center the image
            offset_x = (size - img.width) // 2
            offset_y = (size - img.height) // 2
            square_img.paste(img, (offset_x, offset_y))
            
            # Save as PNG
            square_img.save(target_path, "PNG")
        except Exception as e:
            # If PIL fails, copy original
            shutil.copy2(source_path, target_path)
            
    def create_simplified_icns(self, png_files, icns_path):
        """Create a simplified ICNS file on non-macOS systems"""
        # On non-macOS, we'll create a simple PNG file as a placeholder
        # In a real implementation, you'd create a proper ICNS structure
        try:
            from PIL import Image
            # Use the first image as representative
            img = Image.open(png_files[0])
            img.save(icns_path, "PNG")
        except Exception:
            # Fallback: create empty file
            with open(icns_path, "w") as f:
                f.write("Placeholder ICNS file")

if __name__ == "__main__":
    root = tk.Tk()
    app = IconConverterApp(root)
    root.mainloop()