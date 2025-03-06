from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.schemas.client_config import (
    ClientConfigCreate, ClientConfigUpdate, 
    ClientConfigResponse
    )
from app.crud.client_config import (
    create_client_config,
    get_client_config,
    list_client_config,
    list_active_client_config,
    update_client_config,
    update_client_config_status,
    delete_client_config,
)

router = APIRouter(prefix="/client_config", tags=["client_config"])

# Create a new client_config
@router.post("/", response_model=ClientConfigResponse)
def create_new_config(client_config: ClientConfigCreate, db: Session = Depends(get_db)):
    db_client_config = create_client_config(db, client_config)
    return db_client_config

# Get a client_config by ID
@router.get("/{id}", response_model=ClientConfigResponse)
def get_config_by_id(id: str, db: Session = Depends(get_db)):
    db_client_config = get_client_config(db, id)
    if not db_client_config:
        raise HTTPException(status_code=404, detail="client_config not found")
    return db_client_config

# List all client_configs for a specific client (excluding soft-deleted entries)
@router.get("/list_client_config/{client_id}", response_model=List[ClientConfigResponse])
def list_configs(client_id: str, db: Session = Depends(get_db)):
    return list_client_config(db, client_id)

# List active client_configs for a specific client (excluding soft-deleted entries and is_active True only)
@router.get("/list_active_client_config/{client_id}", response_model=List[ClientConfigResponse])
def list_active_config(client_id: str, db: Session = Depends(get_db)):
    active_client_configs = list_active_client_config(db, client_id)
    # If no active client_configs are found, return an empty list
    return active_client_configs if active_client_configs else []

# Update client send client_config
@router.put("/{id}", response_model=ClientConfigResponse)
def change_config(id: str, client_config_update: ClientConfigUpdate, db: Session = Depends(get_db)):
    db_client_config = update_client_config(db, id, client_config_update)  
    if not db_client_config:
        raise HTTPException(status_code=404, detail="client_config not found or already deleted")    
    return db_client_config

# Update the status of a client_config (activate/deactivate)
@router.put("/{id}/status", response_model=ClientConfigResponse)
def change_config_status(id: str, is_active: bool, db: Session = Depends(get_db)):
    db_client_config = update_client_config_status(db, id, is_active)
    if not db_client_config:
        raise HTTPException(status_code=404, detail="client_config not found or already deleted")
    return db_client_config

# Soft delete a client_config
@router.delete("/{id}", response_model=ClientConfigResponse)
def delete_config(id: str, db: Session = Depends(get_db)):
    db_client_config = delete_client_config(db, id)
    if not db_client_config:
        raise HTTPException(status_code=404, detail="client_config not found")
    return db_client_config
