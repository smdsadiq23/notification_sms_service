import os
from sqlalchemy.orm import Session
from cryptography.fernet import Fernet
from app.models.default_config import DefaultConfig
from app.schemas.default_config import DefaultConfigCreate, DefaultConfigUpdate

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

# Create a new default config
def create_default_config(db: Session, defaultconfig: DefaultConfigCreate):
    # Convert schema to dictionary and encrypt auth_token if provided
    data = defaultconfig.model_dump()
    if data.get("auth_token"):
        data["auth_token"] = encrypt_auth_token(data["auth_token"])    
    # Create a new DefaultConfig instance
    db_default_config = DefaultConfig(**data)
    db.add(db_default_config)
    db.commit()
    db.refresh(db_default_config)
    return db_default_config

# Get a defaultconfig by ID (excluding soft-deleted entries)
def get_default_config(db: Session, id: str):
    return db.query(DefaultConfig).filter(DefaultConfig.id == id, 
                                         DefaultConfig.is_deleted == False).first()  

# List all defaultconfig for a specific default (excluding soft-deleted entries)
def list_default_config(db: Session):
    return db.query(DefaultConfig).filter(DefaultConfig.is_deleted == False).all()

# List active defaultconfig for a specific default (excluding soft-deleted entries and is_active True only)
def list_active_default_config(db: Session):
     return db.query(DefaultConfig).filter(DefaultConfig.is_active == True, 
                                          DefaultConfig.is_deleted == False).all()

# Update defaultconfig details
def update_default_config(db: Session, id: str, DefaultConfig_update: DefaultConfigUpdate):
    db_default_config = db.query(DefaultConfig).filter(
        DefaultConfig.id == id, 
        DefaultConfig.is_deleted == False
    ).first()

    if db_default_config:
        # Get the data from the schema and exclude unset fields
        update_data = DefaultConfig_update.model_dump(exclude_unset=True)

        # Check if 'auth_token' is in the payload and encrypt it if needed
        if 'auth_token' in update_data:
            update_data['auth_token'] = encrypt_auth_token(update_data['auth_token'])

        # Update only the fields that are part of the payload
        for key, value in update_data.items():
            setattr(db_default_config, key, value)

        db.commit()
        db.refresh(db_default_config)
        return db_default_config
    else:
        return None

# Reactivate or deactivate a defaultconfig
def update_default_config_status(db: Session, id: str, is_active: bool):
    db_default_config = db.query(DefaultConfig).filter(DefaultConfig.id == id, DefaultConfig.is_deleted == False).first()
    db_default_config.is_active = is_active
    db.commit()
    db.refresh(db_default_config)
    return db_default_config

# Soft delete a defaultconfig
def delete_default_config(db: Session, id: str):
    db_default_config = db.query(DefaultConfig).filter(DefaultConfig.id == id).first()
    db_default_config.is_deleted = True
    db.commit()
    db.refresh(db_default_config)
    return db_default_config
