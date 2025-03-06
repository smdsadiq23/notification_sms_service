from pydantic import BaseModel
from typing import Optional, Dict, Any
from uuid import UUID

class DefaultMsgTemplateBase(BaseModel):
    config_id: UUID
    content_sid: str
    template_name: str
    language_code: str
    template_json: Dict[str, Any]
    is_active: bool = True
    is_deleted: bool = False

    class Config:
        from_attributes = True

class DefaultMsgTemplateCreate(DefaultMsgTemplateBase):
    pass

class DefaultMsgTemplateUpdate(BaseModel):
    id: Optional[UUID] = None
    config_id: Optional[UUID] = None
    content_sid: Optional[str] = None
    template_name: Optional[str] = None
    language_code: Optional[str] = None
    template_json: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    is_deleted: Optional[bool] = None

class DefaultMsgTemplateResponse(DefaultMsgTemplateBase):
    id: UUID

class DefaultMsgTemplateResponse_Get(BaseModel):
    id: UUID 
    config_id: UUID
    account_sid: str
    from_number: str
    content_sid : str
    template_name: Optional[str] = None
    language_code: Optional[str] = None
    template_json: Optional[Dict[str, Any]] = None
    is_active: bool
    is_deleted: bool    