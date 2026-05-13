"""Instagram Account API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from backend.database import get_db
from backend.models.models import InstagramAccount
from backend.schemas.schemas import (
    InstagramAccountCreate, InstagramAccountUpdate, InstagramAccountResponse
)

router = APIRouter(prefix="/instagram-accounts", tags=["instagram-accounts"])


@router.get("/", response_model=List[InstagramAccountResponse])
def list_instagram_accounts(
    skip: int = 0,
    limit: int = 100,
    user_id: Optional[int] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """List all Instagram accounts."""
    query = db.query(InstagramAccount)

    if user_id:
        query = query.filter(InstagramAccount.user_id == user_id)
    if is_active is not None:
        query = query.filter(InstagramAccount.is_active == is_active)

    return query.offset(skip).limit(limit).all()


@router.get("/{account_id}", response_model=InstagramAccountResponse)
def get_instagram_account(account_id: int, db: Session = Depends(get_db)):
    """Get Instagram account by ID."""
    account = db.query(InstagramAccount).filter(
        InstagramAccount.id == account_id
    ).first()

    if not account:
        raise HTTPException(status_code=404, detail="Instagram account not found")

    return account


@router.post("/", response_model=InstagramAccountResponse, status_code=201)
def create_instagram_account(
    account_data: InstagramAccountCreate,
    db: Session = Depends(get_db)
):
    """Create new Instagram account."""
    # Check if account already exists
    existing = db.query(InstagramAccount).filter(
        InstagramAccount.instagram_user_id == account_data.instagram_user_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Instagram account already exists")

    account = InstagramAccount(
        user_id=account_data.user_id,
        instagram_user_id=account_data.instagram_user_id,
        username=account_data.username,
        access_token=account_data.access_token,
        page_access_token=account_data.page_access_token,
        page_id=account_data.page_id
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


@router.put("/{account_id}", response_model=InstagramAccountResponse)
def update_instagram_account(
    account_id: int,
    update_data: InstagramAccountUpdate,
    db: Session = Depends(get_db)
):
    """Update Instagram account."""
    account = db.query(InstagramAccount).filter(
        InstagramAccount.id == account_id
    ).first()

    if not account:
        raise HTTPException(status_code=404, detail="Instagram account not found")

    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(account, key, value)

    db.commit()
    db.refresh(account)
    return account


@router.delete("/{account_id}", status_code=204)
def delete_instagram_account(account_id: int, db: Session = Depends(get_db)):
    """Delete Instagram account."""
    account = db.query(InstagramAccount).filter(
        InstagramAccount.id == account_id
    ).first()

    if not account:
        raise HTTPException(status_code=404, detail="Instagram account not found")

    db.delete(account)
    db.commit()