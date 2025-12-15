from sqlalchemy import Column, Integer, String, JSON, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base

class ClientScreen(Base):
    __tablename__ = "client_screens"

    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, nullable=False)
    embedding = Column(JSON)
    
    matched_template_id = Column(Integer, ForeignKey("template_screens.id"), nullable=True)
    similarity_score = Column(Float, nullable=True)
    
    generated_description = Column(JSON, nullable=True)
    
    matched_template = relationship("TemplateScreen")
