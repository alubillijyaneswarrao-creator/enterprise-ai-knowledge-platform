import os
import csv
import logging
from io import BytesIO
from typing import BinaryIO
import pypdf
import docx
import openpyxl
from pptx import Presentation

try:
    import easyocr
    import numpy as np
    from PIL import Image
    reader_instance = None
except ImportError:
    easyocr = None

logger = logging.getLogger(__name__)

def parse_pdf(file_stream: BinaryIO) -> str:
    
    try:
        reader = pypdf.PdfReader(file_stream)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        logger.error(f"Error parsing PDF: {e}")
        raise ValueError(f"Failed to parse PDF: {str(e)}")

def parse_docx(file_stream: BinaryIO) -> str:
    
    try:
        doc = docx.Document(file_stream)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text
    except Exception as e:
        logger.error(f"Error parsing DOCX: {e}")
        raise ValueError(f"Failed to parse DOCX: {str(e)}")

def parse_pptx(file_stream: BinaryIO) -> str:
    
    try:
        prs = Presentation(file_stream)
        text = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    text.append(shape.text)
        return "\n".join(text)
    except Exception as e:
        logger.error(f"Error parsing PPTX: {e}")
        raise ValueError(f"Failed to parse PPTX: {str(e)}")

def parse_xlsx(file_stream: BinaryIO) -> str:
    
    try:
        wb = openpyxl.load_workbook(file_stream, read_only=True, data_only=True)
        text_lines = []
        for sheet in wb.sheetnames:
            ws = wb[sheet]
            text_lines.append(f"--- Sheet: {sheet} ---")
            for row in ws.iter_rows(values_only=True):
                if any(row):
                    row_str = " | ".join([str(cell) if cell is not None else "" for cell in row])
                    text_lines.append(row_str)
        return "\n".join(text_lines)
    except Exception as e:
        logger.error(f"Error parsing XLSX: {e}")
        raise ValueError(f"Failed to parse Excel sheet: {str(e)}")

def parse_csv(file_stream: BinaryIO) -> str:
    
    try:
        file_content = file_stream.read()
        try:
            decoded = file_content.decode("utf-8")
        except UnicodeDecodeError:
            decoded = file_content.decode("latin-1")
            
        reader = csv.reader(decoded.splitlines())
        text_lines = []
        for row in reader:
            if any(row):
                text_lines.append(" , ".join(row))
        return "\n".join(text_lines)
    except Exception as e:
        logger.error(f"Error parsing CSV: {e}")
        raise ValueError(f"Failed to parse CSV: {str(e)}")

def parse_image_ocr(file_stream: BinaryIO) -> str:
    
    if not easyocr:
        logger.warning("easyocr is not installed. OCR requested but skipped.")
        return "[OCR Error: easyocr not installed on backend]"
        
    try:
        global reader_instance
        if reader_instance is None:
            logger.info("Initializing EasyOCR reader model...")
            reader_instance = easyocr.Reader(['en'])
            
        img_bytes = file_stream.read()
        pil_img = Image.open(BytesIO(img_bytes)).convert("RGB")
        img_np = np.array(pil_img)
        
        results = reader_instance.readtext(img_np)
        extracted_text = " ".join([res[1] for res in results])
        return extracted_text
    except Exception as e:
        logger.error(f"Error executing OCR: {e}")
        return f"[OCR Failed: {str(e)}]"

def extract_text_from_stream(file_stream: BinaryIO, mime_type: str) -> str:
    
    logger.info(f"Starting text extraction for mime type: {mime_type}")
    
    file_stream.seek(0)
    
    if "pdf" in mime_type:
        return parse_pdf(file_stream)
    elif "wordprocessingml" in mime_type or "docx" in mime_type:
        return parse_docx(file_stream)
    elif "presentationml" in mime_type or "pptx" in mime_type:
        return parse_pptx(file_stream)
    elif "spreadsheetml" in mime_type or "xlsx" in mime_type:
        return parse_xlsx(file_stream)
    elif "csv" in mime_type:
        return parse_csv(file_stream)
    elif "image" in mime_type:
        return parse_image_ocr(file_stream)
    else:
        try:
            content = file_stream.read()
            return content.decode("utf-8")
        except Exception as e:
            raise ValueError(f"Unsupported file type: {mime_type} and could not decode as UTF-8.")