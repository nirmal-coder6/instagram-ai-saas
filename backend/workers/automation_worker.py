"""Automation worker for processing background automation tasks."""
import asyncio
from loguru import logger

from backend.database import get_db_session
from backend.models.models import Message, Conversation, InstagramAccount
from backend.services.automation_service import automation_service
from backend.services.instagram_service import instagram_service


def process_automated_response(conversation_id: int, message_id: int, account_id: int):
    """
    Background job to process automated responses.
    Called by RQ worker.
    """
    logger.info(f"Processing automated response for conversation {conversation_id}")

    try:
        # Run async function in event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            _process_automated_response_async(conversation_id, message_id, account_id)
        )
        loop.close()

        return result

    except Exception as e:
        logger.error(f"Automation worker error: {e}")
        raise


async def _process_automated_response_async(
    conversation_id: int,
    message_id: int,
    account_id: int
):
    """Async processing of automated response."""
    with get_db_session() as db:
        # Get message
        message = db.query(Message).filter(Message.id == message_id).first()
        if not message:
            logger.error(f"Message {message_id} not found")
            return {"error": "Message not found"}

        # Get conversation
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()
        if not conversation:
            logger.error(f"Conversation {conversation_id} not found")
            return {"error": "Conversation not found"}

        # Process automation
        response = await automation_service.process_message(
            message_content=message.content,
            conversation_id=conversation_id,
            instagram_account_id=account_id
        )

        if response:
            # Store automated response
            ai_message = Message(
                conversation_id=conversation_id,
                message_type="text",
                content=response,
                from_user=False,
                is_automated=True,
                ai_response=True
            )
            db.add(ai_message)
            db.commit()

            # Send via Instagram
            send_result = await instagram_service.send_dm(
                recipient_id=conversation.instagram_user_id,
                message=response,
                page_access_token=conversation.instagram_account.page_access_token
            )

            logger.info(f"Sent automated response: {send_result}")

            return {
                "success": True,
                "message_id": ai_message.id,
                "send_result": send_result
            }

        return {"success": True, "automated": False}


def process_comment(comment_id: str, post_id: str, user_id: str, account_id: int):
    """
    Background job to process comment automations.
    """
    logger.info(f"Processing comment {comment_id} for account {account_id}")

    try:
        # TODO: Fetch comment text from Instagram API
        comment_text = ""

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            automation_service.process_comment(
                comment_text=comment_text,
                comment_id=comment_id,
                post_id=post_id,
                user_id=user_id,
                instagram_account_id=account_id
            )
        )
        loop.close()

        return result

    except Exception as e:
        logger.error(f"Comment automation worker error: {e}")
        raise