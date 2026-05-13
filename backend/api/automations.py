"""Automation API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from backend.database import get_db
from backend.models.models import Automation
from backend.schemas.schemas import (
    AutomationCreate, AutomationUpdate, AutomationResponse
)

router = APIRouter(prefix="/automations", tags=["automations"])


@router.get("/", response_model=List[AutomationResponse])
def list_automations(
    skip: int = 0,
    limit: int = 100,
    instagram_account_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """List all automations."""
    query = db.query(Automation)

    if instagram_account_id:
        query = query.filter(Automation.instagram_account_id == instagram_account_id)
    if is_active is not None:
        query = query.filter(Automation.is_active == is_active)

    return query.order_by(Automation.priority.desc()).offset(skip).limit(limit).all()


@router.get("/{automation_id}", response_model=AutomationResponse)
def get_automation(automation_id: int, db: Session = Depends(get_db)):
    """Get automation by ID."""
    automation = db.query(Automation).filter(Automation.id == automation_id).first()

    if not automation:
        raise HTTPException(status_code=404, detail="Automation not found")

    return automation


@router.post("/", response_model=AutomationResponse, status_code=201)
def create_automation(automation_data: AutomationCreate, db: Session = Depends(get_db)):
    """Create new automation."""
    automation = Automation(
        instagram_account_id=automation_data.instagram_account_id,
        name=automation_data.name,
        automation_type=automation_data.automation_type,
        trigger_keywords=automation_data.trigger_keywords,
        response_template=automation_data.response_template,
        ai_prompt_id=automation_data.ai_prompt_id
    )
    db.add(automation)
    db.commit()
    db.refresh(automation)
    return automation


@router.put("/{automation_id}", response_model=AutomationResponse)
def update_automation(
    automation_id: int,
    update_data: AutomationUpdate,
    db: Session = Depends(get_db)
):
    """Update automation."""
    automation = db.query(Automation).filter(Automation.id == automation_id).first()

    if not automation:
        raise HTTPException(status_code=404, detail="Automation not found")

    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(automation, key, value)

    db.commit()
    db.refresh(automation)
    return automation


@router.delete("/{automation_id}", status_code=204)
def delete_automation(automation_id: int, db: Session = Depends(get_db)):
    """Delete automation."""
    automation = db.query(Automation).filter(Automation.id == automation_id).first()

    if not automation:
        raise HTTPException(status_code=404, detail="Automation not found")

    db.delete(automation)
    db.commit()