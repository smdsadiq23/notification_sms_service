import uuid
from sqlalchemy import Column, String, JSON, UUID, UniqueConstraint, Boolean, ForeignKey
from app.db.database import Base
from sqlalchemy.orm import relationship

class ClientMsgTemplate(Base):
    __tablename__ = "client_msg_templates"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    config_id = Column(String, ForeignKey('client_config.id'), nullable=False)  # Foreign key to client config table    
    content_sid = Column(String, nullable=False)
    template_name = Column(String, nullable=False)
    language_code = Column(String, nullable=False)
    template_json = Column(JSON, nullable=False)  # Store the entire JSON structure
    is_active = Column(Boolean, default=True, nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)

    __table_args__ = (
        UniqueConstraint('config_id', 'content_sid', name='client_config_id_content_sid_unique'),
    )

    # Relationship with client_config table
    client_config = relationship("ClientConfig", back_populates="client_msg_template")
