import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), "../backend"))

from app.db.session import SessionLocal
from app.models.template_screen import TemplateScreen
from app.services.embedding_service import embedding_service
from app.services.ocr_service import ocr_service

def seed_templates(directory: str):
    db = SessionLocal()
    
    if not os.path.exists(directory):
        print(f"Directory {directory} does not exist.")
        return

    for filename in os.listdir(directory):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            file_path = os.path.join(directory, filename)
            print(f"Processing {filename}...")
            
            # 1. OCR to get text context
            text = ocr_service.extract_text(file_path)
            
            # 2. Generate Embedding
            embedding = embedding_service.generate_embedding(text[:8000])
            
            # 3. Save to DB
            template = TemplateScreen(
                image_path=file_path,
                module="Unknown", # Placeholder, would need manual tagging or AI inference
                page_name=filename,
                embedding=embedding,
                description_json={"raw_text": text}
            )
            db.add(template)
    
    db.commit()
    print("Seeding complete.")
    db.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python seed_templates.py <directory_path>")
    else:
        seed_templates(sys.argv[1])
