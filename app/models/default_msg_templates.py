import uuid
from sqlalchemy import Column, String, JSON, UUID, UniqueConstraint, Boolean, ForeignKey
from app.db.database import Base
from sqlalchemy.orm import relationship

class DefaultMsgTemplate(Base):
    __tablename__ = "default_msg_templates"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    config_id = Column(String, ForeignKey('default_config.id'), nullable=False)  # Foreign key to default config table    
    content_sid = Column(String, nullable=False)
    template_name = Column(String, nullable=False)
    language_code = Column(String, nullable=False)
    template_json = Column(JSON, nullable=False)  # Store the entire JSON structure
    is_active = Column(Boolean, default=True, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)

    __table_args__ = (
        UniqueConstraint('config_id', 'content_sid', name='default_config_id_content_sid_unique'),
    )

    # Relationship with default_config table
    default_config = relationship("DefaultConfig", back_populates="default_msg_templates")
