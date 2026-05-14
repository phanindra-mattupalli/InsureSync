import fitz

def extract_pdf_text(pdf_path: str) -> str:
    """
    Extracts text from PDF. 
    Warning: Basic extraction only. Real-world apps need OCR fallbacks.
    """
    try:
        doc = fitz.open(pdf_path)
        parts = []
        for page in doc:
            text = page.get_text().strip()
            if text:
                parts.append(text)
            else:
                # If get_text() is empty, this page might be an image.
                # Real implementation would trigger OCR (e.g., Tesseract or DocTR)
                parts.append(f"[IMAGE_PAGE_{page.number + 1}_NO_TEXT_FOUND]")
        
        doc.close()
        full_text = "\n".join(parts)
        
        if not full_text.strip():
            return "ERROR: No text could be extracted. The PDF may be an image or encrypted."
            
        return full_text
    except Exception as e:
        return f"ERROR: PDF Processing failed: {str(e)}"