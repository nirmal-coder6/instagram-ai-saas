"""Chat API routes for AI chatbot interaction."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.models import Conversation, Message
from backend.schemas.schemas import ChatRequest, ChatResponse
from backend.services.ai_service import ai_service
from backend.services.queue_service import queue_service
from backend.config import settings
from datetime import datetime
from loguru import logger

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/send", response_model=ChatResponse)
async def send_chat_message(chat_request: ChatRequest, db: Session = Depends(get_db)):
    """Send a chat message and get AI response."""
    message_content = chat_request.message

    # Find conversation
    conversation = None
    if chat_request.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == chat_request.conversation_id
        ).first()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Store user message
    user_message = Message(
        conversation_id=conversation.id,
        message_type="text",
        content=message_content,
        from_user=True,
        is_automated=False,
        created_at=datetime.utcnow()
    )
    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    # Get AI response
    ai_response = await ai_service.generate_chat_response(
        user_message=message_content,
        conversation_id=conversation.id
    )

    # Store AI response
    ai_message = Message(
        conversation_id=conversation.id,
        message_type="text",
        content=ai_response,
        from_user=False,
        is_automated=True,
        ai_response=True,
        created_at=datetime.utcnow()
    )
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)

    # Send via Instagram (queue for background processing)
    # queue_service.enqueue_automation(
    #     "backend.workers.instagram_worker.send_dm",
    #     conversation.instagram_user_id,
    #     ai_response
    # )

    return ChatResponse(
        response=ai_response,
        conversation_id=conversation.id,
        message_id=ai_message.id,
        is_automated=True
    )


@router.post("/test")
async def test_ai_chat(message: str = "Hello, this is a test message"):
    """Test AI chatbot with a simple message."""
    try:
        response = await ai_service.generate_response(
            user_message=message,
            system_prompt="You are a helpful AI assistant. Keep your responses concise and friendly.",
            conversation_id=None
        )
        return {
            "success": True,
            "message": message,
            "response": response,
            "model": settings.ai_model
        }
    except Exception as e:
        logger.error(f"AI test failed: {e}")
        return {
            "success": False,
            "error": str(e)
        }