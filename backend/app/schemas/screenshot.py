from pydantic import BaseModel
from typing import Optional, Dict, Any, List


class ClientScreenResponse(BaseModel):
    id: int
    image_path: str
    matched_template_id: Optional[int] = None
    similarity_score: Optional[float] = None
    generated_description: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True


class ClientScreenDetail(ClientScreenResponse):
    """Extended response with template details if matched."""
    matched_template_module: Optional[str] = None
    matched_template_page: Optional[str] = None
    
    class Config:
        from_attributes = True
