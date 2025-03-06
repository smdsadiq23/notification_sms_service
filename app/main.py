# app/main.py
from fastapi import FastAPI
from app.routers.default_config import router as default_config_router
from app.routers.client_config import router as client_config_router
from app.routers.default_msg_templates import router as default_msg_templates_router
from app.routers.client_msg_templates import router as client_msg_templates_router
from app.routers.msg_sender import router as msg_sender_router
app = FastAPI()

# Include the router for notification routes
app.include_router(default_config_router)
app.include_router(client_config_router)
app.include_router(default_msg_templates_router)
app.include_router(client_msg_templates_router)
app.include_router(msg_sender_router)


# Start App and Test API
# uvicorn app.main:app --port 8005 --reload
# http://127.0.0.1:8005/docs
