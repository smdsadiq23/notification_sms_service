import os
from sqlalchemy.orm import Session
from cryptography.fernet import Fernet
from app.models.client_config import ClientConfig
from app.schemas.client_config import ClientConfigCreate, ClientConfigUpdate

# Load the encryption key from environment variable
SECRET_KEY = os.getenv("ENCRYPTION_KEY")

# Ensure the key is set, otherwise raise an error
if not SECRET_KEY:
    raise ValueError("ENCRYPTION_KEY is not set in environment variables!")

# Convert string key to bytes
cipher = Fernet(SECRET_KEY.encode())

# Encrypt function
def encrypt_auth_token(auth_token: str) -> str:
    return cipher.encrypt(auth_token.encode()).decode() if auth_token else None

# Decrypt function
def decrypt_auth_token(auth_token: str) -> str:
    return cipher.decrypt(auth_token.encode()).decode() if auth_token else None

# Create a new clientconfig
def create_client_config(db: Session, clientconfig: ClientConfigCreate):
    data = clientconfig.model_dump()
    if data.get("auth_token"):
        data["auth_token"] = encrypt_auth_token(data["auth_token"])    
    # Create a new ClientConfig instance
    db_client_config = ClientConfig(**data)
    db.add(db_client_config)
    db.commit()
    db.refresh(db_client_config)
    return db_client_config

# Get a clientconfig by ID (excluding soft-deleted entries)
def get_client_config(db: Session, id: str):
    return db.query(ClientConfig).filter(ClientConfig.id == id, 
                                         ClientConfig.is_deleted == False).first()  

# List all clientconfig for a specific client (excluding soft-deleted entries)
def list_client_config(db: Session, client_id: str):
    return db.query(ClientConfig).filter(ClientConfig.client_id == client_id, 
                                         ClientConfig.is_deleted == False).all()

# List active clientconfig for a specific client (excluding soft-deleted entries and is_active True only)
def list_active_client_config(db: Session, client_id: str):
     return db.query(ClientConfig).filter(ClientConfig.client_id == client_id, 
                                          ClientConfig.is_active == True, 
                                          ClientConfig.is_deleted == False).all()

# Update clientconfig details
def update_client_config(db: Session, id: str, clientconfig_update: ClientConfigUpdate):
    db_client_config = db.query(ClientConfig).filter(
        ClientConfig.id == id, 
        ClientConfig.is_deleted == False
    ).first()

    if db_client_config:
        # Get the data from the schema and exclude unset fields
        update_data = clientconfig_update.model_dump(exclude_unset=True)

        # Check if 'auth_token' is in the payload and encrypt it if needed
        if 'auth_token' in update_data:
            update_data['auth_token'] = encrypt_auth_token(update_data['auth_token'])        

        # Update only the fields that are part of the payload
        for key, value in update_data.items():
            setattr(db_client_config, key, value)

        db.commit()
        db.refresh(db_client_config)
        return db_client_config
    else:
        return None

# Reactivate or deactivate a clientconfig
def update_client_config_status(db: Session, id: str, is_active: bool):
    db_client_config = db.query(ClientConfig).filter(ClientConfig.id == id, ClientConfig.is_deleted == False).first()
    db_client_config.is_active = is_active
    db.commit()
    db.refresh(db_client_config)
    return db_client_config

# Soft delete a clientconfig
def delete_client_config(db: Session, id: str):
    db_client_config = db.query(ClientConfig).filter(ClientConfig.id == id).first()
    db_client_config.is_deleted = True
    db.commit()
    db.refresh(db_client_config)
    return db_client_config
