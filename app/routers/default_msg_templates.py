from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from app.db.database import get_db
from app.schemas.default_msg_templates import (
    DefaultMsgTemplateCreate,
    DefaultMsgTemplateUpdate,
    DefaultMsgTemplateResponse,
    DefaultMsgTemplateResponse_Get
)
from app.crud.default_msg_templates import (
    create_default_msg_template,
    update_default_msg_template,
    update_default_msg_template_status,
    soft_delete_default_msg_template,    
    get_default_msg_template_by_id,
    list_default_msg_templates,
    list_active_default_msg_templates,
    validate_payload_with_template
)

router = APIRouter(prefix="/default_msg_templates", tags=["default_msg_templates"])

# Create a new template
@router.post("/", response_model=DefaultMsgTemplateResponse)
def create_template(template: DefaultMsgTemplateCreate, db: Session = Depends(get_db)):
    return create_default_msg_template(db, template)

# Get a template by ID
@router.get("/{template_id}", response_model=DefaultMsgTemplateResponse_Get)
def get_template_by_id(template_id: UUID, db: Session = Depends(get_db)):
    template = get_default_msg_template_by_id(db, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template

# Get all templates by client ID
@router.get("/list_templates/", response_model=List[DefaultMsgTemplateResponse_Get])
def list_templates(db: Session = Depends(get_db)):
    templates = list_default_msg_templates(db)
    if not templates:
        raise HTTPException(status_code=404, detail="No templates found")
    return templates

# Get all active templates by client ID
@router.get("/list_active_templates/", response_model=List[DefaultMsgTemplateResponse_Get])
def list_active_templates(db: Session = Depends(get_db)):
    templates = list_active_default_msg_templates(db)
    if not templates:
        raise HTTPException(status_code=404, detail="No active templates found")
    return templates

# Update an existing template
@router.put("/{template_id}", response_model=DefaultMsgTemplateResponse)
def update_template(template_id: UUID, template_update: DefaultMsgTemplateUpdate, db: Session = Depends(get_db)):
    updated_template = update_default_msg_template(db, template_id, template_update)
    if not updated_template:
        raise HTTPException(status_code=404, detail="Template not found")
    return updated_template

# Update template status (activate/deactivate)
@router.put("/{template_id}/status", response_model=DefaultMsgTemplateResponse)
def change_template_status(template_id: UUID, is_active: bool, db: Session = Depends(get_db)):
    updated_status = update_default_msg_template_status(db, template_id, is_active)
    if not updated_status:
        raise HTTPException(status_code=404, detail="Template not found")
    return updated_status

# Soft delete a template
@router.delete("/{template_id}", response_model=DefaultMsgTemplateResponse)
def delete_template(template_id: UUID, db: Session = Depends(get_db)):
    deleted_template = soft_delete_default_msg_template(db, template_id)
    if not deleted_template:
        raise HTTPException(status_code=404, detail="Template not found")
    return deleted_template

# Validate payload with template
@router.post("/{template_id}/validate")
def validate_template(template_id: UUID, payload_parameters: List[dict], db: Session = Depends(get_db)):
    validation_result = validate_payload_with_template(db, template_id, payload_parameters)
    if not validation_result:
        raise HTTPException(status_code=404, detail="Template not found or inactive")
    if validation_result.get("status") == "error":
        raise HTTPException(status_code=400, detail=validation_result.get("detail"))
    return validation_result
