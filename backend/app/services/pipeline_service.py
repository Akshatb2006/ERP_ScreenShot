from sqlalchemy.orm import Session
from app.services.embedding_service import embedding_service
from app.services.matching_service import matching_service
from app.services.ocr_service import ocr_service
from app.services.description_service import description_service
from app.models.client_screen import ClientScreen
from app.core.logger import logger

class PipelineService:
    def process_screenshot(self, db: Session, image_path: str) -> ClientScreen:
        logger.info(f"Processing screenshot: {image_path}")
        
        ocr_text = ocr_service.extract_text(image_path)
        embedding = embedding_service.generate_embedding(ocr_text[:8000])
        
        matched, template, score = matching_service.find_match(db, embedding)
        
        client_screen = ClientScreen(
            image_path=image_path,
            embedding=embedding,
            similarity_score=score
        )
        
        if matched and template:
            logger.info(f"Match found: {template.page_name} (Score: {score})")
            client_screen.matched_template_id = template.id
            client_screen.generated_description = template.description_json
        else:
            logger.info("No match found. Generating new description.")
            description = description_service.generate_description(image_path, ocr_text)
            client_screen.generated_description = description
            
        db.add(client_screen)
        db.commit()
        db.refresh(client_screen)
        
        return client_screen

pipeline_service = PipelineService()
