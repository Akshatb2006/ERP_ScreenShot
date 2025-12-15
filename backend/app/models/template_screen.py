from sqlalchemy import Column, Integer, String, JSON, Text
from app.db.session import Base

class TemplateScreen(Base):
    __tablename__ = "template_screens"

    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, nullable=False)
    module = Column(String, index=True)
    page_name = Column(String, index=True)
    description_json = Column(JSON)
    embedding = Column(JSON) # Storing vector as JSON array
