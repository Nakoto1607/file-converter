from PIL import Image
from pathlib import Path
import pymupdf

# ---------- The Convertion Core ----------
def load_rgb(image_path):
    """Open any image and return it as a plain RGB image, ready for a PDF."""
    img = Image.open(image_path)
    
    # These modes can have transparency. PDFs don't support it, and a plain .convert("RGB") would turn the see-through pixels black.
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA") # make sure there is an alpha channel
        background = Image.new("RGB", img.size, "white") # blank white sheet, same size paste the image onto the white sheet
        background.paste(img, mask=img.split()[-1]) # the alpha channel (last of R, G, B, A) is the mask, so only the visible parts get pasted
        img = background
    else:
        img = img.convert("RGB") # no transparency, just normalise the mode
    return img

def images_to_pdf(image_paths, pdf_path):
    """Combine the images, in list order, into one PDF (one image per page)."""
    pages = []
    for path in image_paths:
        pages.append(load_rgb(path)) # load each image and keep it in order
    
    # Pillow's multi-page PDF trick: save the FIRST image and hand it the rest
    first = pages[0]
    rest = pages[1:] # every page except the first
    first.save(pdf_path, save_all=True, append_images=rest)

def pdf_to_images(pdf_path, out_dir, ext=".png", dpi=150):
    """Render every page of a PDF to its own image file inside out_dir.ext decides the format (.png, .jpg, .webp...); dpi decides the quality."""
    pdf_path = Path(pdf_path)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True) # create the folder if it doesn't exist yet
    # PDF pages are defined at 72 DPI
    zoom = dpi / 72
    matrix = pymupdf.Matrix(zoom, zoom) # same zoom for width and height
    
    # open the PDF; iterating over doc gives one page at a time
    doc = pymupdf.open(pdf_path)
    # start=1 so files are page_1, not page_0
    for number, page in enumerate(doc.pages(), start=1): # doc.pages() hands back the pages one at a time
        pix = page.get_pixmap(matrix=matrix, alpha=False) # render the page into raw pixels
        # wrap the raw pixel bytes in a Pillow image so Pillow can save it
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        filename = f"{pdf_path.stem}_pages_{number}{ext}" # e.g. report_pages_1.png
        img.save(out_dir / filename) # Pillow picks the format from the extension
    doc.close() # release the PDF file so other programs can use it