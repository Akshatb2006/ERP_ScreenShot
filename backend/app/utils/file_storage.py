import shutil
import os
from fastapi import UploadFile
from app.core.config import settings
import uuid

def save_upload_file(upload_file: UploadFile) -> str:
    """Save uploaded file to disk and return the path."""
    filename = f"{uuid.uuid4()}_{upload_file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
        
    return file_path
