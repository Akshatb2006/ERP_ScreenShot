import easyocr
import base64
from app.core.config import settings
from app.core.ai_client import ai_client
from app.core.logger import logger

class OCRService:
    def __init__(self):
        self.reader = None
        if settings.AI_USE_LOCAL_OCR:
            try:
                logger.info("Initializing EasyOCR...")
                self.reader = easyocr.Reader(['en'])
                logger.info("EasyOCR initialized successfully.")
            except Exception as e:
                logger.error(f"Failed to initialize EasyOCR: {e}")

    def extract_text(self, image_path: str) -> str:
        if settings.AI_USE_LOCAL_OCR and self.reader:
            try:
                result = self.reader.readtext(image_path, detail=0)
                return " ".join(result)
            except Exception as e:
                logger.error(f"EasyOCR extraction failed: {e}")
                return ""
        
        try:
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')

            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Extract all visible text from this screenshot. Output only the text, preserving layout where possible."},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
            
            return ai_client.get_chat_completion(messages)
        except Exception as e:
            logger.error(f"Vision API OCR extraction failed: {e}")
            return ""

ocr_service = OCRService()
