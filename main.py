import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path

from converter import images_to_pdf, pdf_to_images
DOWNLOADS = Path.home() / "Downloads" # Default save location for the PDF -> Image tab.

# ---------- The app ----------
class FileConverter(ctk.CTk):                # from CTk, so this class IS the window
    def __init__(self):
        super().__init__()                   # build the actual window first
        self.images = []                     # paths the user picks 
        self.title("File Converter")
        self.geometry("700x500")
        
        # build the two tabs (Image -> PDF, PDF -> Image)
        self.tabs = ctk.CTkTabview(self) # creates the tab container
        self.tabs.pack(fill="both", expand=True, padx=16, pady=16)
        self.tab_image = self.tabs.add("Image to PDF") # first tab name
        self.tab_pdf = self.tabs.add("PDF to Image") # second tab name
        
        self.build_image_tab() # call the command for Image -> PDF tab
        self.build_pdf_tab() # call the command for PDF -> Image tab
    
    # ===== Image -> PDF tab =====
    # builds the widgets: Add button, count label, list area, Convert button
    def build_image_tab(self):
        # button that opens the file picker
        self.add_button = ctk.CTkButton(self.tab_image, text="Add Images :3", command=self.add_image)
        self.add_button.pack(pady=10)
        self.count_label = ctk.CTkLabel(self.tab_image, text="No images selected :(")
        self.count_label.pack()
        # convertion button
        self.convert_button = ctk.CTkButton(self.tab_image, text="Convert to PDF :p", height=36, command=self.convert_to_pdf)
        self.convert_button.pack(side="bottom", fill="x")
        # scrollable box: gets a scrollbar when the list is too long to fit
        self.list_frame = ctk.CTkScrollableFrame(self.tab_image)
        self.list_frame.pack(fill="both", expand=True, pady=10)
    
    # runs when "Add Images" is clicked
    def add_image(self):
        files = filedialog.askopenfilenames(title="Choose Images")
        self.images.extend(files)
        self.refresh_list()
    
    # swaps an image with its neighbour
    def move_image(self, index, step):
        new_index = index + step
        # only move if the new position exists
        if 0 <= new_index < len(self.images):
            # swapping two images 
            self.images[index], self.images[new_index] = self.images[new_index], self.images[index]
            self.refresh_list()
    
    def remove_image(self, index):
        # removing the images
        del self.images[index]
        self.refresh_list()
    
    # clears the list area and rebuilds every row from self.images
    def refresh_list(self):
        # keep the count label in sync
        self.count_label.configure(text=f"{len(self.images)} images selected")
        # destroy the old rows first
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        
        for index, path in enumerate(self.images):
            # one frame per row, holding the name and the three buttons side by side
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            
            # show only the file name
            ctk.CTkLabel(row, text=f"{index + 1}. {Path(path).name}", anchor="w").pack(side="left", fill="x", expand=True)
            
            # lambda wraps the call so each button remembers ITS row number;
            # i=index freezes the value now (without it, every button would use the last row)
            ctk.CTkButton(row, text="↑", width=30, command=lambda i=index: self.move_image(i, -1)).pack(side="left", padx=2) # move image up
            ctk.CTkButton(row, text="↓", width=30, command=lambda i=index: self.move_image(i, +1)).pack(side="left", padx=2) # move image down
            ctk.CTkButton(row, text="✕", width=30, command=lambda i=index: self.remove_image(i)).pack(side="left", padx=2) # delet image
    
    # runs when "Convert to PDF" is clicked
    def convert_to_pdf(self):
        # nothing to convert
        if not self.images:
            messagebox.showinfo("Nothing to convert :p", "Add at least one image first ;3")
            return
        # path that the file follows 
        pdf_path = filedialog.asksaveasfilename(
            title="Save PDF as",
            defaultextension=".pdf", # adds .pdf if the user forgets
            filetypes=[("PDF", "*.pdf")]
        )
        # the user cancelled
        if not pdf_path:
            return
        
        try:
            # call image to pdf with the list 
            # work happens in converter.py
            images_to_pdf(self.images, pdf_path)
            messagebox.showinfo("Done!", f"Saved {Path(pdf_path).name} :]")
        except Exception as error:
            messagebox.showerror("Conversion failed :(\n", str(error))
    
    # ===== PDF -> Image tab =====
    # builds the widgets: PDF picker, output folder, format, quality, Convert button
    def build_pdf_tab(self):
        """ The full PDF path is kept in a plain attribute; the screen shows a separate variable holding only the file name. A StringVar updates any widget linked to it."""
        self.selected_pdf = ""
        self.pdf_name_var = ctk.StringVar(value="No PDF chosen :(")
        self.out_dir_var = ctk.StringVar(value=str(DOWNLOADS))
        self.ext_var = ctk.StringVar(value=".png")
        self.dpi_var = ctk.StringVar(value="150")
        
        # Convert button, packed first so it stays pinned to the bottom
        ctk.CTkButton(self.tab_pdf, text="Convert to images :p", height=36, command=self.convert_to_images).pack(side="bottom", fill="x")
        
        # PDF file row: file name on the left, Browse button on the right
        ctk.CTkLabel(self.tab_pdf, text="PDF file").pack(anchor="w")
        row = ctk.CTkFrame(self.tab_pdf, fg_color="transparent")
        row.pack(fill="x", pady=(0,12))
        ctk.CTkLabel(row, textvariable=self.pdf_name_var, anchor="w").pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Browse :p", width=80, command=self.pick_pdf).pack(side="left", padx=(8, 0))
        
        # output folder row: editable box (the user can type a path) plus a Browse button
        ctk.CTkLabel(self.tab_pdf, text="Save images in (optional)").pack(anchor="w")
        row = ctk.CTkFrame(self.tab_pdf, fg_color="transparent")
        row.pack(fill="x", pady=(0, 12))
        ctk.CTkEntry(row, textvariable=self.out_dir_var).pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="Browse :p", width=80, command=self.pick_folder).pack(side="left", padx=(8, 0))
        
        # format and quality dropdowns; each is linked to its variable
        ctk.CTkLabel(self.tab_pdf, text="Image Format :)").pack(anchor="w")
        ctk.CTkOptionMenu(self.tab_pdf, values=[".png", ".jpg", ".webp", ".bmp", ".tiff"], variable=self.ext_var).pack(anchor="w", pady=(0, 12))
        ctk.CTkLabel(self.tab_pdf, text="Quality (DPI)").pack(anchor="w")
        ctk.CTkOptionMenu(self.tab_pdf, values=["72", "150", "300"], variable=self.dpi_var).pack(anchor="w")
    
    # runs when the PDF "Browse" button is clicked
    def pick_pdf(self):
        path = filedialog.askopenfilename(title="Choose a PDF", filetypes=[("PDF", "*.pdf")])
        if path: # empty string means the user cancelled
            self.selected_pdf = path # the full path
            self.pdf_name_var.set(Path(path).name) # the file name
    
    # runs when the folder "Browse" button is clicked
    def pick_folder(self):
        folder = filedialog.askdirectory(title="Choose a Folder", initialdir=str(DOWNLOADS))
        if folder: # empty folder means the user cancelled or no folder was selected
            self.out_dir_var.set(folder) # the folder path
    
    # runs when "Convert to images" is clicked
    def convert_to_images(self):
        if not self.selected_pdf:
            messagebox.showinfo("No PDF :(", "Choose a PDF first :p")
            return
    
        # if no folder was chosen, save to downloads
        out_dir = self.out_dir_var.get().strip() or DOWNLOADS
        
        try:
            # dropdown values are always strings, so int() turns "150" into the number 150
            pdf_to_images(self.selected_pdf, out_dir, self.ext_var.get(), int(self.dpi_var.get()))
            messagebox.showinfo("Done!", f"Images saved in {out_dir} :]")
        except Exception as error:
            messagebox.showerror("Conversion failed :(", str(error))

# ---------- Run the app ----------
if __name__ == "__main__":          # only runs when you start file
    app = FileConverter()
    app.mainloop()                  # keeps the window open and listening for clicks