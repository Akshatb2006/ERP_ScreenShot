import json
import base64
from app.core.ai_client import ai_client
from app.core.config import settings
from app.core.logger import logger
from typing import Dict, Any
import os

class DescriptionService:
    def __init__(self):
        self.system_prompt = self._load_system_prompt()
    
    def _load_system_prompt(self) -> str:
        try:
            prompt_path = "app/prompts/oracle_expert_prompt.txt"
            if os.path.exists(prompt_path):
                with open(prompt_path, "r") as f:
                    prompt = f.read()
                    if len(prompt) > 1000:
                        logger.warning(f"System prompt is {len(prompt)} chars, truncating to 1000")
                        prompt = prompt[:1000]
                    return prompt
            else:
                logger.warning("System prompt file not found, using default")
                return self._get_default_prompt()
        except Exception as e:
            logger.error(f"Error loading system prompt: {e}")
            return self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        return """You are an Oracle ERP expert. Analyze screenshots and provide structured descriptions in JSON format.
Include: page_name, functionality (brief), key_elements (list), and category (Financials/HCM/SCM/Procurement/Reports/Other)."""
    
    def generate_description(self, image_path: str, ocr_text: str = "") -> Dict[str, Any]:
        try:
            max_ocr_length = 800
            truncated_ocr = ocr_text[:max_ocr_length] if len(ocr_text) > max_ocr_length else ocr_text
            
            if len(ocr_text) > max_ocr_length:
                logger.info(f"Truncated OCR text from {len(ocr_text)} to {max_ocr_length} chars")
            
            messages = []
            
            messages.append({
                "role": "system", 
                "content": self.system_prompt
            })
            
            use_vision = settings.AI_USE_VISION and settings.VISION_MODEL in [
                "llava:latest", "llava:13b", "llava-llama3:latest", "llava-phi3:latest"
            ]
            
            if use_vision:
                logger.info("Using vision mode - loading image")
                try:
                    with open(image_path, "rb") as image_file:
                        base64_image = base64.b64encode(image_file.read()).decode('utf-8')
                    
                    messages.append({
                        "role": "user",
                        "content": [
                            {
                                "type": "text", 
                                "text": f"Analyze this Oracle ERP screenshot. OCR context: {truncated_ocr}\n\nRespond with JSON only."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    })
                except Exception as e:
                    logger.error(f"Error loading image, falling back to text-only: {e}")
                    use_vision = False
            
            if not use_vision:
                logger.info("Using text-only mode")
                messages.append({
                    "role": "user",
                    "content": f"""Analyze this Oracle ERP page based on extracted text.

OCR Text:
{truncated_ocr}

Provide JSON with: page_name, functionality, key_elements (array), category.
Respond with valid JSON only, no markdown."""
                })
            
            logger.info(f"Sending request with {len(messages)} messages")
            
            response_content = ai_client.get_chat_completion(messages)
            
            logger.info(f"Received response: {len(response_content)} chars")
            
            clean_content = response_content.strip()
            if clean_content.startswith("```json"):
                clean_content = clean_content[7:]
            elif clean_content.startswith("```"):
                clean_content = clean_content[3:]
            if clean_content.endswith("```"):
                clean_content = clean_content[:-3]
            
            clean_content = clean_content.strip()
            
            try:
                description = json.loads(clean_content)
                logger.info("Successfully parsed JSON response")
                return description
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse error: {e}")
                logger.error(f"Raw content (first 300 chars): {clean_content[:300]}")
                
                import re
                json_match = re.search(r'\{.*\}', clean_content, re.DOTALL)
                if json_match:
                    try:
                        description = json.loads(json_match.group(0))
                        logger.info("Extracted JSON from response")
                        return description
                    except:
                        pass
                
                return {
                    "page_name": "Unknown ERP Page",
                    "functionality": "Failed to parse AI response",
                    "key_elements": [word for word in truncated_ocr.split()[:10] if len(word) > 3][:5],
                    "category": "Other",
                    "error": f"JSON parse failed: {str(e)}",
                    "raw_response_preview": clean_content[:200]
                }
                
        except Exception as e:
            logger.error(f"Description generation failed: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            
            return {
                "page_name": "ERP Screenshot",
                "functionality": "Error generating description",
                "key_elements": ["Processing error"],
                "category": "Other",
                "error": str(e)
            }

description_service = DescriptionService()