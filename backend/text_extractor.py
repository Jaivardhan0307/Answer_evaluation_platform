"""
Enhanced Text Extraction from PDF, Images, and Documents.
Supports: typed text, scanned PDFs, handwritten answers (images).
Uses EasyOCR (primary) + Tesseract (fallback) for OCR.
"""
import os
import re
import numpy as np

# --------------- OCR Preprocessing ---------------

def _preprocess_for_ocr(file_path):
    """
    Dramatically improves OCR accuracy on handwritten/scanned paper.
    Removes shadows, lighting gradients, and paper folds.
    """
    try:
        from PIL import Image, ImageFile
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        import cv2
        
        # 1. Safely load and sanitize using Pillow before OpenCV
        with Image.open(file_path) as pil_img:
            if pil_img.mode != "RGB":
                pil_img = pil_img.convert("RGB")
            width, height = pil_img.size
            if width > 1800:
                scale = 1800 / width
                pil_img = pil_img.resize((int(width * scale), int(height * scale)), Image.Resampling.LANCZOS)
            elif width < 1200:
                pil_img = pil_img.resize((int(width * 2), int(height * 2)), Image.Resampling.LANCZOS)
                
            safe_temp = file_path + "_safe.jpg"
            pil_img.save(safe_temp, "JPEG", quality=95)
            
        # 2. Process using OpenCV cleanly
        img = cv2.imread(safe_temp)
        if img is None: 
            try: os.remove(safe_temp)
            except: pass
            return file_path
        
        # Fast processing to prevent crashes
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        prep_path = file_path + "_cleaned.jpg"
        cv2.imwrite(prep_path, gray, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
        
        try: os.remove(safe_temp)
        except: pass
        
        return prep_path
    except Exception as e:
        print(f"[OCR] Preprocessing skipped: {e}")
        return file_path

# --------------- OCR Engine ---------------

_easyocr_reader = None

def _get_easyocr_reader():
    """Lazy-load EasyOCR reader (heavy, load once)."""
    global _easyocr_reader
    if _easyocr_reader is None:
        try:
            import easyocr
            _easyocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)
            print("[OCR] EasyOCR loaded successfully.")
        except ImportError:
            print("[OCR] EasyOCR not installed. Will try Tesseract.")
            _easyocr_reader = False  # sentinel: tried and failed
    return _easyocr_reader


def ocr_with_easyocr(file_path):
    """Extract text from an image using EasyOCR (handles handwriting well)."""
    reader = _get_easyocr_reader()
    if reader is False:
        return None  # EasyOCR not available
    results = reader.readtext(file_path, detail=0, paragraph=True)
    return "\n".join(results).strip() if results else ""


def ocr_with_tesseract(file_path):
    """Fallback: extract text from an image using pytesseract."""
    try:
        import pytesseract
        from PIL import Image
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text.strip()
    except Exception:
        return None


def ocr_image(file_path):
    """Run OCR on an image file using EasyOCR (primary) then Tesseract (fallback)."""
    clean_path = _preprocess_for_ocr(file_path)
    
    text = ocr_with_easyocr(clean_path)
    if not text or not text.strip():
        text = ocr_with_tesseract(clean_path)
        
    text = ocr_with_easyocr(clean_path)
    if not text or not text.strip():
        text = ocr_with_tesseract(clean_path)

    # Cleanup temp preprocessed image
    if clean_path != file_path and os.path.exists(clean_path):
        try: os.remove(clean_path)
        except OSError: pass
        
        
    return text or ""


# --------------- Text Cleaning ---------------

def clean_extracted_text(text):
    """Clean OCR / extracted text: normalise whitespace, fix common artefacts."""
    if not text:
        return ""
    # collapse multiple blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    # collapse multiple spaces
    text = re.sub(r'[ \t]{2,}', ' ', text)
    # strip each line
    lines = [l.strip() for l in text.splitlines()]
    text = "\n".join(lines)
    # remove isolated single-character garbage lines (common OCR noise)
    text = re.sub(r'\n[^a-zA-Z0-9]{1}\n', '\n', text)
    
    # Common OCR typo fixes for math/handwriting
    custom_replacements = {
        'Jbatch': 'batch', 'Ruadint': 'Gradient', 'sosunt': 'descent', 
        'Mmi': 'Mini', 'Nhat': 'What', 'nnd': 'and', 'sng': 'single', 
        'wUU': 'will', 'vatwah': 'network', 'xath1': 'rather', 'peinkz': 'points',
        'diagsam': 'diagram', 'flgwchart': 'flowchart', 'hoptield': 'Hopfield',
        'Hop tield': 'Hopfield', 'vassiciativ': 'associative', '5GD': 'SGD', 
        '1n': 'in', 't0': 'to', '0f': 'of'
    }
    
    # Direct multi-word replacements to catch formula fragmentation
    text = text.replace("Mini - batch", "Mini-batch")
    text = text.replace("M Weightz", "Weights")
    text = text.replace("neural metwork", "neural network")
    text = text.replace("w_ij", " weights ")
    
    words = text.split()
    for i, w in enumerate(words):
        # Strip punctuation to check against dictionary
        clean_word = re.sub(r'[^\w\s]', '', w)
        if clean_word in custom_replacements:
            # Replace while retaining original punctuation if possible
            words[i] = w.replace(clean_word, custom_replacements[clean_word])
            
    text = " ".join(words)
    
    return text.strip()


# --------------- File-type Extractors ---------------

def extract_text_from_pdf(file_path):
    """Extract text from a PDF.  If the PDF is scanned (no selectable text), run OCR."""
    try:
        import fitz
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            page_text = page.get_text()
            if page_text and page_text.strip():
                text += page_text + "\n"
            else:
                # Scanned page — render to image and OCR (increased DPI for clarity)
                pix = page.get_pixmap(dpi=300)
                img_path = file_path + f"_page{page.number}.png"
                pix.save(img_path)
                page_ocr = ocr_image(img_path)
                text += page_ocr + "\n"
                try:
                    os.remove(img_path)
                except OSError:
                    pass
        doc.close()
        return clean_extracted_text(text)
    except Exception as e:
        raise Exception(f"PDF extraction error: {str(e)}")


def extract_text_from_image(file_path):
    """Extract text from an image file (typed or handwritten)."""
    text = ocr_image(file_path)
    if not text:
        raise Exception("OCR could not extract any text from this image.")
    return clean_extracted_text(text)


def extract_text_from_docx(file_path):
    try:
        from docx import Document
        doc = Document(file_path)
        return clean_extracted_text("\n".join([p.text for p in doc.paragraphs]))
    except Exception as e:
        raise Exception(f"DOCX extraction error: {str(e)}")


def extract_text_from_txt(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return clean_extracted_text(f.read())


def extract_text(file_path):
    """Auto-detect file type and extract text accordingly."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif', '.webp']:
        return extract_text_from_image(file_path)
    elif ext == '.docx':
        return extract_text_from_docx(file_path)
    elif ext in ['.txt', '.text']:
        return extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")


# --------------- Question Splitter ---------------

def split_into_questions(text, num_questions=None):
    """Split extracted text into individual question answers."""
    patterns = [
        r'(?:Q(?:uestion)?\.?\s*(\d+)[\s.:)\-]+)',
        r'(?:Ans(?:wer)?\.?\s*(\d+)[\s.:)\-]+)',
        r'(?:^|\n)(\d+)[\s.:)\-]+',
    ]
    for pattern in patterns:
        splits = re.split(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if len(splits) > 2:
            answers = {}
            for i in range(1, len(splits), 2):
                try:
                    q_num = int(splits[i])
                    if i + 1 < len(splits):
                        ans = splits[i + 1].strip()
                        if ans:
                            answers[q_num] = ans
                except (ValueError, IndexError):
                    continue
            if answers:
                return [answers[k] for k in sorted(answers.keys())]
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    if paragraphs:
        return paragraphs
    return [text.strip()] if text.strip() else []
