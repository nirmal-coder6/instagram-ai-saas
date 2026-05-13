"""AI Prompt API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.database import get_db
from backend.models.models import AIPrompt
from backend.schemas.schemas import (
    AIPromptCreate, AIPromptUpdate, AIPromptResponse
)

router = APIRouter(prefix="/ai-prompts", tags=["ai-prompts"])


@router.get("/", response_model=List[AIPromptResponse])
def list_prompts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all AI prompts."""
    return db.query(AIPrompt).offset(skip).limit(limit).all()


@router.get("/{prompt_id}", response_model=AIPromptResponse)
def get_prompt(prompt_id: int, db: Session = Depends(get_db)):
    """Get AI prompt by ID."""
    prompt = db.query(AIPrompt).filter(AIPrompt.id == prompt_id).first()

    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")

    return prompt


@router.post("/", response_model=AIPromptResponse, status_code=201)
def create_prompt(prompt_data: AIPromptCreate, db: Session = Depends(get_db)):
    """Create new AI prompt."""
    prompt = AIPrompt(
        name=prompt_data.name,
        description=prompt_data.description,
        system_prompt=prompt_data.system_prompt,
        user_prompt_template=prompt_data.user_prompt_template,
        model=prompt_data.model,
        temperature=prompt_data.temperature,
        max_tokens=prompt_data.max_tokens
    )
    db.add(prompt)
    db.commit()
    db.refresh(prompt)
    return prompt


@router.put("/{prompt_id}", response_model=AIPromptResponse)
def update_prompt(
    prompt_id: int,
    update_data: AIPromptUpdate,
    db: Session = Depends(get_db)
):
    """Update AI prompt."""
    prompt = db.query(AIPrompt).filter(AIPrompt.id == prompt_id).first()

    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")

    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(prompt, key, value)

    db.commit()
    db.refresh(prompt)
    return prompt


@router.delete("/{prompt_id}", status_code=204)
def delete_prompt(prompt_id: int, db: Session = Depends(get_db)):
    """Delete AI prompt."""
    prompt = db.query(AIPrompt).filter(AIPrompt.id == prompt_id).first()

    if not prompt:
        raise HTTPException(status_code=404, detail="Prompt not found")

    db.delete(prompt)
    db.commit()