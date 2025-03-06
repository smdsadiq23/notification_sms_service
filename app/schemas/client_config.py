from pydantic import BaseModel
from typing import Optional
from uuid import UUID

class ClientConfig(BaseModel):
    client_id: UUID
    account_sid: str
    auth_token: str
    from_number: str
    notification_type: Optional[str]
    country_code: Optional[int]
    notification_limit: Optional[int]
    is_active: bool = True
    is_deleted: bool = False

    class Config:
        from_attributes = True

class ClientConfigCreate(ClientConfig):
    pass

class ClientConfigUpdate(ClientConfig):
    client_id: Optional[UUID] = None
    account_sid: Optional[str] = None
    auth_token: Optional[str] = None
    from_number: Optional[str] = None
    notification_type: Optional[str] = None
    country_code: Optional[int] = None
    notification_limit: Optional[int] = None
    is_active: Optional[bool] = None
    is_deleted: Optional[bool] = None

class ClientConfigResponse(ClientConfig):
    id: UUID
