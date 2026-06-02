# Tool responsible for extracting medicine details from invoice
# Supports both PDF and image invoices
# Uses pypdf for PDF text extraction and pytesseract for image OCR
# Returns structured JSON with medicine name, quantity, price

import os
import json
import pytesseract
from PIL import Image
from pypdf import PdfReader
from tools.base_tool import BaseTool
from services.llm_service import get_llm
from utils.logger import get_logger

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


logger = get_logger(__name__)

class ExtractionTool(BaseTool):
    name = "extraction_tool"
    description = "Extracts medicine name, quantity and price from invoice PDF or image"

    def __init__(self):
        # Initialize LLM for structured extraction from raw text
        self.llm = get_llm()

    def _extract_text_from_pdf(self, file_path: str) -> str:
        # Extract raw text from each page of PDF invoice
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text

    def _extract_text_from_image(self, file_path: str) -> str:
        # Use OCR to extract text from image invoice
        image = Image.open(file_path)
        return pytesseract.image_to_string(image)

#     def _parse_with_llm(self, raw_text: str) -> list:
#         # Send raw extracted text to LLM
#         # LLM returns structured JSON list of medicines
#         prompt = f"""
# You are a medical invoice parser.
# Extract all medicines from the invoice text below.
# Return ONLY a valid JSON array. No explanation. No markdown.

# Format:
# [
#   {{"medicine_name": "...", "quantity": ..., "price": ...}},
#   ...
# ]

# Invoice Text:
# {raw_text}
# """
#         response = self.llm.invoke(prompt)
#         content = response.content.strip()

#         # Clean any markdown code blocks if present
#         content = content.replace("```json", "").replace("```", "").strip()

#         return json.loads(content)


    def _parse_with_llm(self, raw_text: str) -> list:
        
        # Send raw extracted text to LLM
        # qwen3 returns thinking tags — strip them before parsing JSON
        prompt = f"""Extract all medicines from the invoice text below.
    Return ONLY a valid JSON array. No explanation. No markdown. No thinking.

    Format:
    [
    {{"medicine_name": "...", "quantity": ..., "price": ...}}
    ]

    Invoice Text:
    {raw_text}
    """
        response = self.llm.invoke(prompt)
        content = response.content.strip()

    # Strip qwen3 thinking tags if present
        if "<think>" in content:
            content = content.split("</think>")[-1].strip()

        # Clean markdown code blocks
        content = content.replace("```json", "").replace("```", "").strip()

        # Find JSON array in response
        start = content.find("[")
        end = content.rfind("]") + 1
        if start == -1 or end == 0:
            raise ValueError(f"No JSON array found in LLM response: {content[:200]}")

        return json.loads(content[start:end])

    def run(self, file_path: str) -> list:
        # Guardrail: check file exists and is supported format
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Invoice file not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        if ext not in [".pdf", ".png", ".jpg", ".jpeg"]:
            raise ValueError(f"Unsupported file type: {ext}")

        # Extract raw text based on file type
        logger.info(f"Extracting text from {ext} invoice")
        if ext == ".pdf":
            raw_text = self._extract_text_from_pdf(file_path)
        else:
            raw_text = self._extract_text_from_image(file_path)

        if not raw_text.strip():
            raise ValueError("No text extracted from invoice")

        # Parse extracted text into structured medicine list
        medicines = self._parse_with_llm(raw_text)
        logger.info(f"Extracted {len(medicines)} medicines from invoice")
        return medicines