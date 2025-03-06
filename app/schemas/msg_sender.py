from pydantic import BaseModel, Field
from typing import List, Dict

class SmsLanguage(BaseModel):
    code: str = Field(..., example="string")

class SmsTemplate(BaseModel):
    name: str = Field(..., example="string")
    language: SmsLanguage
    parameters: Dict[str, str] = Field(..., example={"1": "value1", "2": "value2", "3": "value3"})

class SmsParam(BaseModel):
    template: SmsTemplate

class SmsMessage(BaseModel):
    client_id: str = Field(..., example="string")
    channel_identifiers: List[str] = Field(..., example=["string"])
    sms_param: SmsParam
