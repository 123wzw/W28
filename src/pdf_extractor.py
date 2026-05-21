import pdfplumber
import io
from typing import Optional


class PDFExtractor:
    @staticmethod
    def extract_text(file_storage) -> Optional[str]:
        try:
            file_bytes = file_storage.read()
            text = ""

            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"

            return text.strip() if text else None
        except Exception as e:
            raise Exception(f"PDF 提取失败: {str(e)}")

    @staticmethod
    def extract_text_from_file(file_path: str) -> Optional[str]:
        try:
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
            return text.strip() if text else None
        except Exception as e:
            raise Exception(f"PDF 提取失败: {str(e)}")
