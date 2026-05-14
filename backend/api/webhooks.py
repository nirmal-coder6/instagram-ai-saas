"""Instagram Webhook handlers."""
import json
from datetime import datetime
from fastapi import APIRouter, Request, Header, HTTPException, BackgroundTasks, Query, Response
from typing import Optional

from backend.config import settings
from backend.database import get_db_session
from backend.models.models import (
    WebhookLog, Conversation, Message, InstagramAccount
)
from backend.services.instagram_service import instagram_service
from backend.services.automation_service import automation_service
from backend.services.queue_service import queue_service
from loguru import logger

router = APIRouter(prefix="/webhook", tags=["webhooks"])


def verify_signature(payload: str, signature: Optional[str]) -> bool:
    """Verify webhook signature."""
    return instagram_service.verify_webhook_signature(payload, signature or "")


@router.get("/instagram")
async def instagram_webhook_verify(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_verify_token: str = Query(..., alias="hub.verify_token"),
    hub_challenge: str = Query(..., alias="hub.challenge"),
    response: Response = None
):
    """Verify Instagram webhook subscription."""
    from fastapi import Response as FastResponse

    if instagram_service.verify_webhook_mode(hub_mode, hub_verify_token):
        logger.info(f"Webhook verified with challenge: {hub_challenge}")
        return Response(content=hub_challenge, media_type="text/plain")

    logger.warning(f"Webhook verification failed: mode={hub_mode}, token={hub_verify_token[:10]}...")
    return Response(content="Verification failed", status_code=403)


@router.post("/instagram")
async def instagram_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_hub_signature_256: Optional[str] = Header(None)
):
    """Handle Instagram webhook events."""
    payload = await request.body()
    payload_str = payload.decode("utf-8")

    # Log webhook
    webhook_log = WebhookLog(
        webhook_type="instagram",
        payload=json.loads(payload_str),
        headers=dict(request.headers),
        created_at=datetime.utcnow()
    )

    # Verify signature
    signature_valid = verify_signature(payload_str, x_hub_signature_256)
    webhook_log.signature_valid = signature_valid

    if not signature_valid:
        webhook_log.processing_error = "Invalid signature"
        logger.warning("Invalid webhook signature received")

    # Process webhook in background
    background_tasks.add_task(
        process_webhook_event,
        payload_str,
        webhook_log
    )

    return {"status": "ok"}


async def process_webhook_event(payload_str: str, webhook_log: WebhookLog):
    """Process webhook event in background."""
    try:
        with get_db_session() as db:
            db.add(webhook_log)

            payload = json.loads(payload_str)
            entry = payload.get("entry", [{}])[0]

            # Parse messaging events
            if "messaging" in entry:
                for event in entry["messaging"]:
                    await process_messaging_event(event, db)

            # Parse comment events
            if "changes" in entry:
                for change in entry["changes"]:
                    await process_comment_event(change, db)

            webhook_log.processed = True
            db.commit()

    except Exception as e:
        logger.error(f"Webhook processing error: {e}")
        webhook_log.processing_error = str(e)
        webhook_log.processed = False

        with get_db_session() as db:
            db.add(webhook_log)
            db.commit()


async def process_messaging_event(event: dict, db):
    """Process messaging webhook event."""
    sender_id = event["sender"]["id"]
    recipient_id = event["recipient"]["id"]
    message = event.get("message", {})
    message_text = message.get("text", "")
    message_id = message.get("id")

    logger.info(f"Received DM from {sender_id}: {message_text[:50]}...")

    # Find Instagram account
    ig_account = db.query(InstagramAccount).filter(
        InstagramAccount.instagram_user_id == recipient_id,
        InstagramAccount.is_active == True
    ).first()

    if not ig_account:
        logger.warning(f"No active account found for {recipient_id}")
        return

    # Find or create conversation
    conversation = db.query(Conversation).filter(
        Conversation.instagram_user_id == sender_id,
        Conversation.instagram_account_id == ig_account.id
    ).first()

    if not conversation:
        conversation = Conversation(
            instagram_account_id=ig_account.id,
            instagram_user_id=sender_id,
            instagram_username=sender_id,  # Could fetch username
            last_message_at=datetime.utcnow()
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # Store incoming message
    incoming_message = Message(
        conversation_id=conversation.id,
        instagram_message_id=message_id,
        message_type=message.get("type", "text"),
        content=message_text,
        from_user=True,
        is_automated=False,
        created_at=datetime.utcnow()
    )
    db.add(incoming_message)
    db.commit()

    # Update conversation timestamp
    conversation.last_message_at = datetime.utcnow()

    # Queue automation processing
    queue_service.enqueue_automation(
        "backend.workers.automation_worker.process_automated_response",
        conversation.id,
        incoming_message.id,
        ig_account.id
    )


async def process_comment_event(change: dict, db):
    """Process comment webhook event."""
    field = change.get("field")
    value = change.get("value", {})

    if field == "comments":
        comment_text = value.get("text", "")
        comment_id = value.get("id")
        post_id = value.get("media_id")
        user_id = value.get("from", {}).get("id", "")

        logger.info(f"Received comment from {user_id}: {comment_text[:50]}...")

        # TODO: Find matching Instagram account and trigger automations
        # queue_service.enqueue_automation("backend.workers.automation_worker.process_comment", ...)