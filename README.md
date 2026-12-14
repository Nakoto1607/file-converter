# File Converter

A small desktop app, built with Python and customtkinter, that converts in both directions:

- **Image → PDF:** combine one or more images into a single PDF, in the order you choose.
- **PDF → Image:** turn every page of a PDF into its own image file.

It's built for everyday "I just need this converted" jobs: pick a file, click a button, done.

---

## Features

**Image → PDF**
- Opens any image format Pillow can read (JPG, PNG, WEBP, BMP, GIF, TIFF and more)
- Select several images at once, and add more later
- Reorder pages with ↑ / ↓ buttons, or remove an image with ✕
- Transparent images (PNG, GIF) get a white background instead of turning black
- Pick where to save the PDF with a standard "Save as" dialog

**PDF → Image**
- Renders every page of a PDF to its own image
- Output formats in the app: `.png`, `.jpg`, `.webp`, `.bmp`, `.tiff`
- Quality (DPI) options: 72, 150 or 300
- Saves to your **Downloads** folder by default, or any folder you choose
- Shows only the PDF's file name, not its whole path

**Both**
- Friendly pop-ups for "nothing selected", success, and errors instead of crashes

---

## Project structure

```
file_converter/
├── main.py                # the window and buttons (GUI)
├── converter.py           # the conversion logic (no GUI code)
├── requirements.txt       # the libraries the project needs
├── FileConverter.spec     # PyInstaller build settings (only if you build an exe)
├── .gitignore             # files Git should skip (venv, caches, build output)
├── README.md
└── venv/                  # your virtual environment (not committed to Git)
```

The code is split in two on purpose. `converter.py` knows how to convert files and nothing about windows, so you can test it on its own or reuse it in another project. `main.py` is only the interface and calls into `converter.py`.

---

## Requirements

- Python 3.9 or newer (tkinter ships with the standard Windows and macOS installers)
- [customtkinter](https://github.com/TomSchimansky/CustomTkinter): the modern-looking GUI layer on top of tkinter
- [Pillow](https://python-pillow.org/): opens and saves images, and writes the PDFs
- [PyMuPDF](https://pymupdf.readthedocs.io/): renders PDF pages into images (no extra software like Poppler needed)
- [PyInstaller](https://pyinstaller.org/) *(optional)*: only needed if you want to build a Windows `.exe`; the app itself runs without it

---

## Installation

1. Open a terminal in the project folder.

2. Create and activate a virtual environment:

   ```powershell
   # Windows (PowerShell)
   python -m venv venv
   venv\Scripts\activate
   ```

   ```bash
   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the libraries from `requirements.txt`:

   ```bash
   pip install -r requirements.txt
   ```

   This installs the exact versions the project was built with. If you ever add a library, update the file from inside the active virtual environment:

   ```bash
   python -m pip freeze > requirements.txt
   ```

   The `>` is what sends the list into the file; without it, pip only prints the list on screen.

---

## Running the app

With the virtual environment active:

```bash
python main.py
```

### Open it without a terminal (Windows)

Create a desktop or folder shortcut that launches the app with the virtual environment's `pythonw.exe` (the version of Python that doesn't open a console window):

1. Right-click where you want the shortcut, then **New → Shortcut**.
2. For the location, enter the full path to `pythonw.exe` inside `venv\Scripts`, followed by the full path to `main.py`, each in quotes:

   ```
   "C:\path\to\file_converter\venv\Scripts\pythonw.exe" "C:\path\to\file_converter\main.py"
   ```

3. Name it "File Converter". Optionally set **Start in** (right-click → Properties) to the project folder.

The shortcut keeps working as long as the project folder and its `venv` stay where they are. If the app doesn't open, run `python main.py` in a terminal to see the error message, because `pythonw` hides it.

### Build a standalone app folder (optional)

[PyInstaller](https://pyinstaller.org/) can package the app so it runs without Python installed. From the project folder, with the virtual environment active:

```powershell
pip install pyinstaller
pyinstaller --noconfirm --onedir --windowed --collect-all customtkinter --name "FileConverter" main.py
```

The result is a folder, not a single file:

```
dist/
└── FileConverter/
    ├── FileConverter.exe
    └── _internal/
```

Notes:

- **Keep the folder together.** `FileConverter.exe` needs the `_internal` folder next to it. To install the app somewhere, copy or move the whole `FileConverter` folder, then make a shortcut to the `.exe` if you want one on the desktop.
- `--onedir` (a folder) starts faster than `--onefile` (a single exe) and is less likely to be flagged by antivirus tools.
- `--collect-all customtkinter` is needed so customtkinter's theme files are included.
- If the app closes immediately, rebuild once **without** `--windowed` and run it from a terminal so the error message is visible. If the error mentions a missing `pymupdf` module, add `--collect-all pymupdf` to the command.
- The build is a snapshot of the code, so rebuild after changing `main.py` or `converter.py`. The saved settings live in `FileConverter.spec`, so you can repeat the build with `pyinstaller --noconfirm FileConverter.spec`.
- **Windows Smart App Control may block it.** A build you make yourself is unsigned, and Smart App Control blocks unsigned apps it has no reputation data for. See Troubleshooting. The `pythonw.exe` shortcut above avoids the problem.
- The `build/` and `dist/` folders are generated output and are not committed to Git.

---

## How to use it

### Image → PDF

1. Open the **Image to PDF** tab.
2. Click **Add Images** and select one or more files. You can click it again to add more.
3. Put the images in the order you want the pages. Use ↑ and ↓ to move a row, ✕ to remove it. The number next to each name is its page number.
4. Click **Convert to PDF**, choose a name and location, and save.

### PDF → Image

1. Open the **PDF to Image** tab.
2. Click **Browse** next to *PDF file* and choose your PDF.
3. Optionally click **Browse** next to *Save images in* to pick another folder (default: Downloads).
4. Choose an image format and a quality (DPI).
5. Click **Convert to images**.

Files are named after the PDF, one per page:

```
report_pages_1.png
report_pages_2.png
report_pages_3.png
```

**Which DPI should I pick?**

| DPI | Good for | File size |
|-----|----------|-----------|
| 72  | quick previews, small files | smallest |
| 150 | everyday use (the default) | medium |
| 300 | printing, zooming in, text you need to read clearly | largest |

---

## How it works

All the conversion logic lives in `converter.py`.

| Function | What it does |
|----------|--------------|
| `load_rgb(image_path)` | Opens any image and returns it as a plain RGB image. Images that may have transparency (`RGBA`, `LA`, `P` modes) are pasted onto a white background, using their alpha channel as a mask, because PDFs don't support transparency and a plain RGB conversion would turn the see-through areas black. |
| `images_to_pdf(image_paths, pdf_path)` | Loads every image with `load_rgb`, then saves them as one multi-page PDF. Pillow writes multi-page PDFs by saving the first image and appending the rest (`save_all=True, append_images=...`). |
| `pdf_to_images(pdf_path, out_dir, ext=".png", dpi=150)` | Opens the PDF with PyMuPDF and renders each page to raw pixels, wraps them in a Pillow image, and saves it. The extension you pass decides the format. PDF pages are defined at 72 DPI, so the zoom factor is `dpi / 72`. |

### Using the converter without the GUI

Because the logic is separate, you can use it directly in a script:

```python
from converter import images_to_pdf, pdf_to_images

# several images -> one PDF (pages in this order)
images_to_pdf(["cover.png", "page1.jpg", "page2.webp"], "output.pdf")

# every page of a PDF -> PNG files at 300 DPI
pdf_to_images("output.pdf", "out_folder", ext=".png", dpi=300)

# any extension Pillow can save works here, even ones not in the app's dropdown
pdf_to_images("output.pdf", "out_folder", ext=".gif")
```

---

## Known limitations

These are the current behaviours, not bugs. Several are on the roadmap below.

- **Big jobs freeze the window.** Conversion runs on the same thread as the interface, so a large PDF or many images can make the window unresponsive until it finishes.
- **Pages are not zero-padded.** `report_pages_10.png` sorts before `report_pages_2.png` in some file lists.
- **Existing images are overwritten without asking** when you convert a PDF into a folder that already contains files with the same names.
- **Many pages means many files** in one folder (Downloads by default), since there's no per-PDF subfolder yet.
- **Password-protected PDFs aren't supported.** You'll get a "Conversion failed" message.
- **Only the first frame** of animated or multi-frame images (GIF, multi-page TIFF) is used.
- **Photo rotation isn't corrected.** Phone photos that rely on an orientation tag may appear rotated in the PDF.
- **Page size follows the image.** Each PDF page takes the size of its image, with no A4/Letter option yet.
- **The image picker doesn't filter by file type.** Choosing a file that isn't an image shows a "Conversion failed" message when you convert.

---

## Troubleshooting

| Problem | Likely cause and fix |
|---------|---------------------|
| `ModuleNotFoundError: No module named 'customtkinter'` (or `PIL`, `pymupdf`) | The virtual environment isn't active, or the libraries aren't installed. Activate `venv` and run `pip install -r requirements.txt`. |
| Windows blocks the `.exe` ("Smart App Control blocked an app") | Smart App Control blocks unsigned apps, and there's no way to allow a single app. Launch the app through the `pythonw.exe` shortcut instead (see *Running the app*), or turn Smart App Control off in Windows Security → App & browser control, which lowers that protection. |
| PowerShell refuses to run `venv\Scripts\activate` | Run `Set-ExecutionPolicy -Scope Process RemoteSigned` in that terminal window, then activate again. |
| `ModuleNotFoundError: No module named 'tkinter'` (mostly Linux) | Install tkinter for your system, for example `sudo apt install python3-tk`. |
| `ModuleNotFoundError: No module named 'converter'` | Run `main.py` from the project folder, and make sure `converter.py` is in the same folder. |
| "Conversion failed" with a message about an image | The file may be corrupted or not an image. Remove it from the list and try again. |
| The window freezes during conversion | Expected for large files (see Known limitations). Wait for the "Done!" message. |
| Pylance underlines `doc` in the page loop | The loop uses `doc.pages()` rather than iterating `doc` directly, which is the form Pylance's type checker understands. |

---

## Roadmap

Ideas for future improvements:

- [ ] Save PDF pages into a subfolder named after the PDF
- [ ] Convert only chosen pages (for example `1-3, 5`)
- [ ] A4 / Letter page sizes with margins for Image → PDF
- [ ] Run conversions in the background with a progress bar
- [ ] Support password-protected PDFs
- [ ] Zero-padded page numbers in file names
- [ ] Correct photo rotation from the orientation tag
- [ ] Drag-and-drop file support

---

## Credits

Built with [customtkinter](https://github.com/TomSchimansky/CustomTkinter), [Pillow](https://python-pillow.org/) and [PyMuPDF](https://pymupdf.readthedocs.io/).