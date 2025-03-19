import re
import json
import requests
from sqlalchemy.orm import Session
from app.models.client_config import ClientConfig
from app.models.default_config import DefaultConfig
from app.models.default_msg_templates import DefaultMsgTemplate
from app.models.client_msg_templates import ClientMsgTemplate
from app.crud.client_config import decrypt_auth_token as client_decrypt_token
from app.crud.default_config import decrypt_auth_token as default_decrypt_token
from app.crud.client_msg_templates import validate_payload_with_template as client_validate_template
from app.crud.default_msg_templates import validate_payload_with_template as default_validate_template

def sanitize_mobile_number_sms(phone: str) -> str:
    """Cleans the phone number by removing spaces and non-numeric characters except '+'. 
    Ensures the number starts with '+' and removes leading zeros after '+'.
    """
    phone = re.sub(r'[^\d+]', '', phone)  # Remove all non-digit characters except '+'
    if not phone.startswith('+'):
        phone = '+' + phone
    phone = re.sub(r'^\+0+', '+', phone)  # Remove leading zeros after '+'
    return phone

def send_sms_message(db: Session, payload: dict):
    client_id = payload.get("client_id")
    channel_identifiers = payload.get("channel_identifiers", [])
    sms_param = payload.get("sms_param")

    if not client_id or not channel_identifiers or not sms_param:
        return {"status": "error", "detail": "Missing client_id, channel_identifiers, or sms_param"}

    # Fetch configuration
    config = db.query(ClientConfig).filter_by(client_id=client_id, is_active=True, is_deleted=False).first() or \
             db.query(DefaultConfig).filter_by(is_active=True, is_deleted=False).first()
    
    if not config:
        return {"status": "error", "detail": "Configuration not found"}

    # Decrypt the authentication token
    auth_token = client_decrypt_token(config.auth_token) if isinstance(config, ClientConfig) else default_decrypt_token(config.auth_token)

    # Determine the correct template model (ClientMsgTemplate or DefaultMsgTemplate)
    template_model = ClientMsgTemplate if isinstance(config, ClientConfig) else DefaultMsgTemplate

    # Fetch the stored SMS template
    template = sms_param.get("template", {})
    template_record = db.query(template_model).filter_by(
        template_name=template.get("name"),
        language_code=template.get("language", {}).get("code"),
        config_id=config.id,
        is_active=True,
        is_deleted=False
    ).first()

    if not template_record:        
        print(template.get("name"))
        print(template.get("language", {}).get("code"))
        return {"status": "error", "detail": "Template not found for provided config, name, and language"}

    # Validate payload parameters against stored template
    validator = client_validate_template if isinstance(config, ClientConfig) else default_validate_template
    validation_result = validator(
        db,
        template_id=template_record.id,
        payload_parameters=template.get("parameters", {})
    )

    if validation_result.get("status") == "error":
        return {"status": "error", "detail": validation_result.get("detail", "Invalid message template")}

    # Retrieve ContentSid
    content_sid = validation_result.get("content_sid")
    if not content_sid:
        return {"status": "error", "detail": "ContentSid not found in the validated template"}

    results = []

    # Twilio configuration
    twilio_account_sid = config.account_sid
    twilio_auth_token = auth_token
    twilio_from_number = config.from_number

    for channel_identifier in channel_identifiers:
        sanitized_to = sanitize_mobile_number_sms(channel_identifier)
        if not sanitized_to:
            results.append({"channel_identifier": channel_identifier, "status": "error", "detail": "Invalid phone number format"})
            continue

        # Convert parameters to JSON string
        content_variables_dict = template.get("parameters", {})
        content_variables = json.dumps(content_variables_dict)

        # Debugging logs
        print(f"Sending SMS to {sanitized_to} with ContentSid: {content_sid}")
        print(f"ContentVariables JSON: {content_variables}")

        # Twilio API request URL
        twilio_url = f"https://api.twilio.com/2010-04-01/Accounts/{twilio_account_sid}/Messages.json"

        # Request payload
        sms_payload = {
            "To": sanitized_to,
            "From": twilio_from_number,
            "ContentSid": content_sid,
            "ContentVariables": content_variables
        }

        try:
            response = requests.post(
                twilio_url,
                auth=(twilio_account_sid, twilio_auth_token),
                data=sms_payload
            )

            results.append({
                "channel_identifier": channel_identifier,
                "status": "success" if response.status_code == 201 else "error",
                "detail": response.json() if response.ok else response.text
            })
        except Exception as e:
            results.append({
                "channel_identifier": channel_identifier,
                "status": "error",
                "detail": str(e)
            })

    return {"results": results}