from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.models.template_screen import TemplateScreen
from app.services.embedding_service import embedding_service
from app.services.ocr_service import ocr_service
from app.utils.file_storage import save_upload_file
from app.utils.image_helpers import validate_image
from app.schemas.template import TemplateScreenResponse, TemplateScreenCreate
from app.core.logger import logger

router = APIRouter()


@router.get("/templates", response_model=List[TemplateScreenResponse])
def list_templates(
    skip: int = 0,
    limit: int = 100,
    module: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(TemplateScreen)
    if module:
        query = query.filter(TemplateScreen.module == module)
    
    templates = query.offset(skip).limit(limit).all()
    return templates


@router.get("/templates/{template_id}", response_model=TemplateScreenResponse)
def get_template(template_id: int, db: Session = Depends(get_db)):
    template = db.query(TemplateScreen).filter(TemplateScreen.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.delete("/templates/{template_id}")
def delete_template(template_id: int, db: Session = Depends(get_db)):
    template = db.query(TemplateScreen).filter(TemplateScreen.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    db.delete(template)
    db.commit()
    return {"message": f"Template {template_id} deleted successfully"}


@router.post("/templates", response_model=TemplateScreenResponse)
async def create_template(
    file: UploadFile = File(...),
    module: str = Form(...),
    page_name: str = Form(...),
    purpose: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    content = await file.read()
    if not validate_image(content):
        raise HTTPException(status_code=400, detail="Invalid image file")
    
    await file.seek(0)
    file_path = save_upload_file(file)
    
    try:
        ocr_text = ocr_service.extract_text(file_path)
        
        embedding = embedding_service.generate_embedding(ocr_text[:8000])
        
        template = TemplateScreen(
            image_path=file_path,
            module=module,
            page_name=page_name,
            embedding=embedding,
            description_json={
                "module": module,
                "page_name": page_name,
                "purpose": purpose or "Not specified",
                "business_context": f"Oracle ERP {module} module - {page_name}",
                "key_elements": [],
                "user_actions": [],
                "notes_issues": [],
                "ocr_text_preview": ocr_text[:500] if ocr_text else ""
            }
        )
        
        db.add(template)
        db.commit()
        db.refresh(template)
        
        logger.info(f"Created template: {module} - {page_name}")
        return template
        
    except Exception as e:
        logger.error(f"Failed to create template: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/templates/modules/list")
def list_modules(db: Session = Depends(get_db)):
    modules = db.query(TemplateScreen.module).distinct().all()
    return {"modules": [m[0] for m in modules if m[0]]}
