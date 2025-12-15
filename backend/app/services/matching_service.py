import numpy as np
from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from app.models.template_screen import TemplateScreen
from app.core.logger import logger

class MatchingService:
    def compute_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        if not vec1 or not vec2:
            return 0.0
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

    def find_match(self, db: Session, target_embedding: List[float], threshold: float = 0.80) -> Tuple[bool, Optional[TemplateScreen], float]:
        templates = db.query(TemplateScreen).all()
        best_match = None
        best_score = -1.0
        
        for template in templates:
            if not template.embedding:
                continue
            
            score = self.compute_similarity(target_embedding, template.embedding)
            
            if score > best_score:
                best_score = score
                best_match = template
        
        if best_score >= threshold:
            return True, best_match, best_score
        
        return False, best_match, best_score

matching_service = MatchingService()
