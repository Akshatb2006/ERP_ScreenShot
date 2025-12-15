from pydantic import BaseModel
from typing import Optional, Dict, Any, List


class TemplateScreenBase(BaseModel):
    module: str
    page_name: str


class TemplateScreenCreate(TemplateScreenBase):
    purpose: Optional[str] = None


class TemplateScreenResponse(BaseModel):
    id: int
    image_path: str
    module: Optional[str] = None
    page_name: Optional[str] = None
    description_json: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True
