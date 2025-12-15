from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.pipeline_service import pipeline_service
from app.utils.file_storage import save_upload_file
from app.utils.image_helpers import validate_image
from app.schemas.screenshot import ClientScreenResponse

router = APIRouter()

@router.post("/process", response_model=ClientScreenResponse)
async def process_screenshot(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a screenshot and run the full analysis pipeline.
    """
    # 1. Validate and Save
    content = await file.read()
    if not validate_image(content):
        raise HTTPException(status_code=400, detail="Invalid image file")
    
    await file.seek(0)
    file_path = save_upload_file(file)
    
    # 2. Run Pipeline
    try:
        result = pipeline_service.process_screenshot(db, file_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
