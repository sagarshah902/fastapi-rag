from typing import List
import io
from pdfminer.high_level import extract_text_to_fp
from pdfminer.layout import LAParams
from ..core.logger import logger

def extract_text_from_pdf_bytes(content: bytes) -> str:
    output_string = io.StringIO()
    laparams = LAParams()
    try:
        extract_text_to_fp(io.BytesIO(content), output_string, laparams=laparams, output_type='text')
        return output_string.getvalue()
    except Exception as e:
        logger.exception("Failed to extract PDF text")
        raise

def extract_text_from_txt_bytes(content: bytes) -> str:
    return content.decode("utf-8", errors="ignore")
