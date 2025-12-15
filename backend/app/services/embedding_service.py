from typing import List
from app.core.ai_client import ai_client
from app.core.logger import logger

class EmbeddingService:
    def generate_embedding(self, text: str) -> List[float]:
        return ai_client.get_embedding(text)

    def generate_image_embedding(self, image_path: str) -> List[float]:
        pass

embedding_service = EmbeddingService()
