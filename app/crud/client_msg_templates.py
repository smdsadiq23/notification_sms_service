from sqlalchemy.orm import Session
from uuid import UUID
from typing import Dict
from app.models.client_config import ClientConfig
from app.models.client_msg_templates import ClientMsgTemplate
from app.schemas.client_msg_templates import (
    ClientMsgTemplateCreate,
    ClientMsgTemplateUpdate
)

# Insert a new template
def create_client_msg_template(db: Session, template: ClientMsgTemplateCreate):
    db_template = ClientMsgTemplate(**template.model_dump())
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template

# Get a template by ID
def get_client_msg_template_by_id(db: Session, template_id: UUID):
    db_client_msg_template = (
        db.query(ClientMsgTemplate, ClientConfig.account_sid)
        .join(ClientConfig, ClientMsgTemplate.config_id == ClientConfig.id)
        .filter(ClientMsgTemplate.id == template_id, ClientMsgTemplate.is_deleted == False)
        .first()
    )

    if db_client_msg_template:
        # Format the result as a dictionary with custom fields
        template_data, account_sid, from_number = db_client_msg_template
        response = {
            'id': template_data.id,
            'config_id': template_data.config_id,
            'account_sid': account_sid,
            'from_number': from_number,
            'content_sid': template_data.content_sid,
            'template_name': template_data.template_name,
            'language_code': template_data.language_code,
            'template_json': template_data.template_json,
            'is_active': template_data.is_active,
            'is_deleted': template_data.is_deleted
        }
        return response
    else:
        return None   

# Get all templates
def list_client_msg_templates(db: Session):
    db_client_msg_template = (
        db.query(ClientMsgTemplate, ClientConfig.account_sid)
        .join(ClientConfig, ClientMsgTemplate.config_id == ClientConfig.id)
        .filter(ClientMsgTemplate.is_deleted == False)
        .all()
    )

    if db_client_msg_template:
        # Format the result as a dictionary with custom fields
        response = [{
            'id': template_data.id,
            'config_id': template_data.config_id,
            'account_sid': account_sid,
            'from_number': from_number,
            'content_sid': template_data.content_sid,
            'template_name': template_data.template_name,
            'language_code': template_data.language_code,
            'template_json': template_data.template_json,
            'is_active': template_data.is_active,
            'is_deleted': template_data.is_deleted
        } for template_data, account_sid, from_number in db_client_msg_template]
        return response
    else:
        return []  # Return an empty list if no channels are found

# Get all active templates
def list_active_client_msg_templates(db: Session):  
    db_client_msg_template = (
        db.query(ClientMsgTemplate, ClientConfig.account_sid)
        .join(ClientConfig, ClientMsgTemplate.config_id == ClientConfig.id)
        .filter(ClientMsgTemplate.is_active == True, ClientMsgTemplate.is_deleted == False)
        .all()
    )

    if db_client_msg_template:
        # Format the result as a dictionary with custom fields
        response = [{
            'id': template_data.id,
            'config_id': template_data.config_id,
            'account_sid': account_sid,
            'from_number': from_number,
            'content_sid': template_data.content_sid,
            'template_name': template_data.template_name,
            'language_code': template_data.language_code,
            'template_json': template_data.template_json,
            'is_active': template_data.is_active,
            'is_deleted': template_data.is_deleted
        } for template_data, account_sid, from_number in db_client_msg_template]
        return response
    else:
        return []  # Return an empty list if no channels are found

# Update an existing template
def update_client_msg_template(db: Session, template_id: UUID, template_update: ClientMsgTemplateUpdate):
    db_template = db.query(ClientMsgTemplate).filter(ClientMsgTemplate.id == template_id).first()
    if not db_template:
        return None

    for key, value in template_update.model_dump(exclude_unset=True).items():
        setattr(db_template, key, value)

    db.commit()
    db.refresh(db_template)
    return db_template

# Update template status (activate/deactivate)
def update_client_msg_template_status(db: Session, template_id: UUID, is_active: bool):
    db_template = db.query(ClientMsgTemplate).filter(ClientMsgTemplate.id == template_id).first()
    if not db_template:
        return None

    db_template.is_active = is_active
    db.commit()
    db.refresh(db_template)
    return db_template

# Soft delete a template
def soft_delete_client_msg_template(db: Session, template_id: UUID):
    db_template = db.query(ClientMsgTemplate).filter(ClientMsgTemplate.id == template_id).first()
    if not db_template:
        return None

    db_template.is_deleted = True
    db.commit()
    db.refresh(db_template)
    return db_template

# Validate payload against template_json parameters (values only)
def validate_payload_with_template(db: Session, template_id: UUID, payload_parameters: Dict[str, str]):
    """
    Validates the SMS payload parameters against the expected template_json structure.
    
    - Ensures all keys in `payload_parameters` exist in `template_json`.
    - Ensures no extra or missing keys.
    - Ensures all keys are numeric and values are strings.
    - Returns content_sid if validation is successful.
    """
    db_template = db.query(ClientMsgTemplate).filter(
        ClientMsgTemplate.id == template_id,
        ClientMsgTemplate.is_deleted == False,
        ClientMsgTemplate.is_active == True
    ).first()

    if not db_template:
        return {"status": "error", "detail": "Template not found or inactive"}

    # Extract expected parameters directly from template_json
    template_parameters = db_template.template_json
    content_sid = db_template.content_sid  # Retrieve content_sid from template

    if not isinstance(template_parameters, dict):
        return {"status": "error", "detail": "Invalid template format in database"}

    expected_keys = set(template_parameters.keys())  # Extract numeric keys from template_json
    provided_keys = set(payload_parameters.keys())

    # Ensure payload only contains expected keys
    if provided_keys - expected_keys:
        return {"status": "error", "detail": f"Unexpected parameters: {provided_keys - expected_keys}"}
    
    if expected_keys - provided_keys:
        return {"status": "error", "detail": f"Missing parameters: {expected_keys - provided_keys}"}

    # Validate key format and value types
    for key, value in payload_parameters.items():
        if not key.isdigit():
            return {"status": "error", "detail": f"Invalid key '{key}'. Expected numeric keys like '1', '2', etc."}
        if not isinstance(value, str):
            return {"status": "error", "detail": f"Invalid value for key '{key}'. Expected a string."}

    return {
        "status": "success",
        "message": "Payload structure is valid",
        "content_sid": content_sid
    }