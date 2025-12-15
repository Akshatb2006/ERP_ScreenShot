import requests
from sentence_transformers import SentenceTransformer
from app.core.config import settings
from app.core.logger import logger
from typing import List, Dict, Any, Optional
import json

class AIClient:
    def __init__(self):
        self.base_url = settings.AI_BASE_URL.rstrip('/')
        self.api_key = settings.AI_API_KEY
        self.embedding_model = settings.EMBEDDING_MODEL
        self.vision_model = settings.VISION_MODEL
        self.timeout = settings.AI_TIMEOUT
        
        self.local_embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
    
    def get_embedding(self, text: str) -> List[float]:
        try:
            embedding = self.local_embedding_model.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def get_chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: Optional[str] = None, 
        response_format: Optional[Dict] = None,
        max_retries: int = 2
    ) -> str:
        import time
        
        last_error = None
        for attempt in range(max_retries + 1):
            try:
                if attempt > 0:
                    wait_time = min(30 * (2 ** (attempt - 1)), 60)
                    logger.info(f"Retry attempt {attempt}/{max_retries} after {wait_time}s wait")
                    time.sleep(wait_time)
                
                payload = {
                    "model": model or self.vision_model,
                    "messages": messages,
                    "stream": False
                }
                
                if response_format:
                    payload["response_format"] = response_format
                
                url = f"{self.base_url}/chat/completions"
                
                logger.info(f"Sending request to {url}")
                logger.info(f"Model: {payload['model']}")
                logger.debug(f"Messages: {json.dumps(messages, indent=2)}")
                
                response = requests.post(
                    url,
                    headers=self.headers,
                    json=payload,
                    timeout=self.timeout
                )
                
                logger.info(f"Response status: {response.status_code}")
                
                if response.status_code != 200:
                    logger.error(f"API Error Response: {response.text}")
                    response.raise_for_status()
                
                response_data = response.json()
                logger.debug(f"Response data: {json.dumps(response_data, indent=2)}")
                
                if "choices" in response_data and len(response_data["choices"]) > 0:
                    content = response_data["choices"][0]["message"]["content"]
                    logger.info(f"Successfully received response ({len(content)} chars)")
                    return content
                else:
                    logger.error(f"Unexpected response format: {response_data}")
                    raise ValueError(f"Unexpected response format - no choices found")
                
            except requests.exceptions.Timeout as e:
                last_error = e
                logger.error(f"Request timeout after {self.timeout} seconds (attempt {attempt + 1}/{max_retries + 1})")
                if attempt < max_retries:
                    continue
                raise Exception(f"Request timeout - the API took longer than {self.timeout} seconds to respond after {max_retries + 1} attempts")
            
            except requests.exceptions.ConnectionError as e:
                last_error = e
                logger.error(f"Connection error: {str(e)} (attempt {attempt + 1}/{max_retries + 1})")
                if attempt < max_retries:
                    continue
                raise Exception(f"Could not connect to API at {self.base_url}. Check your internet connection and API URL.")
            
            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP error: {str(e)}")
                if hasattr(e, 'response') and e.response is not None:
                    logger.error(f"Response status: {e.response.status_code}")
                    logger.error(f"Response content: {e.response.text}")
                    
                    if e.response.status_code == 401:
                        raise Exception("Authentication failed. Check your API key.")
                    elif e.response.status_code == 404:
                        raise Exception(f"Model not found. Check available models.")
                    elif e.response.status_code == 429:
                        raise Exception("Rate limit exceeded. Please try again later.")
                    else:
                        raise Exception(f"API error {e.response.status_code}: {e.response.text}")
                raise Exception(f"API returned an error: {str(e)}")
            
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {type(e).__name__}: {str(e)}")
                if hasattr(e, 'response') and e.response is not None:
                    logger.error(f"Response content: {e.response.text}")
                raise Exception(f"API request failed: {str(e)}")
            
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {str(e)}")
                raise Exception(f"Invalid JSON response from API")
            
            except Exception as e:
                logger.error(f"Error generating chat completion: {type(e).__name__}: {str(e)}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
                raise

ai_client = AIClient()