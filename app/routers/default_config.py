from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas.default_config import (
    DefaultConfigCreate, DefaultConfigUpdate, 
    DefaultConfigResponse
    )
from app.crud.default_config import (
    create_default_config,
    get_default_config,
    list_default_config,
    list_active_default_config,
    update_default_config,
    update_default_config_status,
    delete_default_config,
)

router = APIRouter(prefix="/default_config", tags=["default_config"])

# Create a new default_config
@router.post("/", response_model=DefaultConfigResponse)
def create_new_config(default_config: DefaultConfigCreate, db: Session = Depends(get_db)):
    db_default_config = create_default_config(db, default_config)
    return db_default_config

# Get a default_config by ID
@router.get("/{id}", response_model=DefaultConfigResponse)
def get_config_by_id(id: str, db: Session = Depends(get_db)):
    db_default_config = get_default_config(db, id)
    if not db_default_config:
        raise HTTPException(status_code=404, detail="default_config not found")
    return db_default_config

# List all default_configs for a specific default (excluding soft-deleted entries)
@router.get("/list_default_config/", response_model=List[DefaultConfigResponse])
def list_configs(db: Session = Depends(get_db)):
    default_configs = list_default_config(db)
    return default_configs if default_configs else []

# List active default_configs for a specific default (excluding soft-deleted entries and is_active True only)
@router.get("/list_active_default_config/", response_model=List[DefaultConfigResponse])
def list_active_config(db: Session = Depends(get_db)):
    active_default_configs = list_active_default_config(db)
    # If no active default_configs are found, return an empty list
    return active_default_configs if active_default_configs else []

# Update default send default_config
@router.put("/{id}", response_model=DefaultConfigResponse)
def change_config(id: str, default_config_update: DefaultConfigUpdate, db: Session = Depends(get_db)):
    db_default_config = update_default_config(db, id, default_config_update)  
    if not db_default_config:
        raise HTTPException(status_code=404, detail="default_config not found or already deleted")    
    return db_default_config

# Update the status of a default_config (activate/deactivate)
@router.put("/{id}/status", response_model=DefaultConfigResponse)
def change_config_status(id: str, is_active: bool, db: Session = Depends(get_db)):
    db_default_config = update_default_config_status(db, id, is_active)
    if not db_default_config:
        raise HTTPException(status_code=404, detail="default_config not found or already deleted")
    return db_default_config

# Soft delete a default_config
@router.delete("/{id}", response_model=DefaultConfigResponse)
def delete_config(id: str, db: Session = Depends(get_db)):
    db_default_config = delete_default_config(db, id)
    if not db_default_config:
        raise HTTPException(status_code=404, detail="default_config not found")
    return db_default_config
