import uuid
from sqlalchemy import Column, UUID, String, Integer, Boolean, ForeignKey
from app.db.database import Base
from sqlalchemy.orm import relationship

class ClientConfig(Base):
    __tablename__ = "client_config"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)  # Ensure unique and non-null
    client_id = Column(String, nullable=False)
    account_sid = Column(String, nullable=False)
    auth_token = Column(String, nullable=False)  # JSON field to store auth_token, can be null
    from_number = Column(String, nullable=False)
    notification_type = Column(String, nullable=True) 
    country_code = Column(Integer, nullable=True)
    notification_limit = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)  # Default active status
    is_deleted = Column(Boolean, default=False, nullable=False)  # Default soft-deleted status

    ## Relationship with client_msg_templates table
    client_msg_template = relationship(
        "ClientMsgTemplate",
        back_populates="client_config",
        cascade="all, delete-orphan"  # Ensure child records are properly managed
    )