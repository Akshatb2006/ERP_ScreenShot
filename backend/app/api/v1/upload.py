from fastapi import APIRouter, UploadFile, File, HTTPException
from app.utils.file_storage import save_upload_file
from app.utils.image_helpers import validate_image

router = APIRouter()

@router.post("/upload")
async def upload_screenshot(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    content = await file.read()
    if not validate_image(content):
        raise HTTPException(status_code=400, detail="Invalid image file")
    
    await file.seek(0)
    
    file_path = save_upload_file(file)
    return {"filename": file.filename, "file_path": file_path}
